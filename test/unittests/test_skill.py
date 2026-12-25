import os
import tempfile
import threading
import unittest
from os.path import dirname
from unittest.mock import patch

from ovos_bus_client.message import Message
from ovos_bus_client.session import Session
from ovos_plugin_manager.skills import find_skill_plugins
from ovos_utils.messagebus import FakeBus
from ovos_workshop.skill_launcher import SkillLoader

import ovos_skill_dictation
from ovos_skill_dictation import DictationSkill

SKILL_ID = "ovos-skill-dictation.openvoiceos"


class TestPlugin(unittest.TestCase):
    def test_find_plugin(self):
        self.assertIn(SKILL_ID, list(find_skill_plugins()))


class TestSkillLoading(unittest.TestCase):
    def setUp(self):
        # the source (__init__.py) and locale of this skill live at the package
        # root, so the SkillLoader is pointed at the installed package directory
        self.path = dirname(ovos_skill_dictation.__file__)

    def test_from_class(self):
        bus = FakeBus()
        skill = DictationSkill()
        skill._startup(bus, SKILL_ID)
        self.assertEqual(skill.bus, bus)
        self.assertEqual(skill.skill_id, SKILL_ID)

    def test_from_plugin(self):
        bus = FakeBus()
        for skill_id, plug in find_skill_plugins().items():
            if skill_id == SKILL_ID:
                skill = plug()
                skill._startup(bus, SKILL_ID)
                self.assertEqual(skill.bus, bus)
                self.assertEqual(skill.skill_id, SKILL_ID)
                break
        else:
            raise RuntimeError("plugin not found")

    def test_from_loader(self):
        bus = FakeBus()
        loader = SkillLoader(bus, self.path)
        loader.load()
        self.assertEqual(loader.instance.bus, bus)


class TestDictationState(unittest.TestCase):
    def setUp(self):
        self.skill = DictationSkill()
        self.skill._startup(FakeBus(), SKILL_ID)

    def test_starts_not_dictating(self):
        from ovos_bus_client.session import Session
        self.assertFalse(self.skill.is_dictating(Session("s")))

    def test_start_sets_dictating(self):
        from ovos_bus_client.message import Message
        from ovos_bus_client.session import Session, SessionManager
        sess = Session("s")
        msg = Message("start", {}, {"session": sess.serialize()})
        self.skill.start_dictation(msg)
        self.assertTrue(self.skill.is_dictating(SessionManager.get(msg)))

    def test_stop_without_start_does_not_raise(self):
        from ovos_bus_client.message import Message
        from ovos_bus_client.session import Session
        sess = Session("never-started")
        msg = Message("stop", {}, {"session": sess.serialize()})
        # a bare stop for an unknown session must restore the listener cleanly
        self.skill.stop_dictation(msg)
        self.assertFalse(self.skill.is_dictating(sess))

    def test_stop_intent_dialog_when_dictating(self):
        # regression test: when dictation IS active, the stop intent must
        # confirm the stop, not claim dictation was never active
        from ovos_bus_client.message import Message
        from ovos_bus_client.session import Session, SessionManager
        sess = Session("dictating-session")
        start_msg = Message("start", {}, {"session": sess.serialize()})
        self.skill.start_dictation(start_msg)
        self.assertTrue(self.skill.is_dictating(SessionManager.get(start_msg)))

        stop_msg = Message("stop", {}, {"session": sess.serialize()})
        # stop_dictation writes a saved transcript under ~/Documents/dictations;
        # redirect that to a throwaway tmpdir so the test never touches the
        # real home directory
        with tempfile.TemporaryDirectory() as fake_home:
            with patch("os.path.expanduser", return_value=fake_home), \
                    patch.object(self.skill, "speak_dialog") as mock_speak:
                self.skill.handle_stop_dictation_intent(stop_msg)
        mock_speak.assert_called_once_with("stop")

    def test_stop_intent_dialog_when_not_dictating(self):
        # regression test: when dictation was never active, the stop intent
        # must say so, not confirm a stop that never happened
        from ovos_bus_client.message import Message
        from ovos_bus_client.session import Session
        sess = Session("idle-session")
        stop_msg = Message("stop", {}, {"session": sess.serialize()})
        with patch.object(self.skill, "speak_dialog") as mock_speak:
            self.skill.handle_stop_dictation_intent(stop_msg)
        mock_speak.assert_called_once_with("not_dictating")


class TestDictationFileName(unittest.TestCase):
    def setUp(self):
        self.skill = DictationSkill()
        self.skill._startup(FakeBus(), SKILL_ID)

    def _assert_saved_as(self, name, file_name):
        context = {"session": Session("file-name", lang="en-US").serialize()}
        self.skill.start_dictation(Message("start", {"name": name}, context))
        with tempfile.TemporaryDirectory() as fake_home:
            with patch("os.path.expanduser", return_value=fake_home), \
                    patch("time.time", return_value=1234.5):
                self.skill.stop_dictation(Message("stop", {}, context))
            folder = f"{fake_home}/Documents/dictations"
            self.assertEqual(os.listdir(folder), [file_name])
            self.assertTrue(os.path.isfile(f"{folder}/{file_name}"))

    def test_normal_name_is_kept(self):
        self._assert_saved_as("Reunião de 2ª-feira v1.2", "Reunião de 2ª-feira v1.2.txt")

    def test_name_with_slash(self):
        self._assert_saved_as("shopping/monday", "shopping-monday.txt")

    def test_name_with_backslash(self):
        self._assert_saved_as("shopping\\monday", "shopping-monday.txt")

    def test_name_of_only_dots_uses_timestamp(self):
        self._assert_saved_as("..", "1234.5.txt")


class TestGuiForEverySession(unittest.TestCase):
    """ovos-gui routes a page by the session in the message context. A page
    without the caller's session lands on the screen of the local device."""

    def setUp(self):
        self.skill = DictationSkill()
        self.skill._startup(FakeBus(), SKILL_ID)
        self.gui_messages = []
        for topic in ("gui.value.set", "gui.page.show"):
            self.skill.bus.on(topic, self.gui_messages.append)

    def _start_dictation(self, session_id):
        context = {"session": Session(session_id, lang="en-US").serialize()}
        self.skill.start_dictation(Message("start", {"name": "notes"}, context))
        return context

    def _converse(self, context, utterance):
        # workshop runs converse in its own thread
        done = threading.Event()
        self.skill.bus.once("skill.converse.response", lambda _: done.set())
        self.skill.bus.emit(Message(f"{SKILL_ID}.converse.request",
                                    {"utterances": [utterance], "lang": "en-US"}, context))
        self.assertTrue(done.wait(10))

    def _assert_text_page_sent_to(self, session_id, text):
        values = [m for m in self.gui_messages if m.msg_type == "gui.value.set"]
        pages = [m for m in self.gui_messages if m.msg_type == "gui.page.show"]
        self.assertTrue(values)
        for message in values:
            self.assertEqual(message.data["text"], text)
        self.assertEqual([m.data["page_names"] for m in pages], [["SYSTEM_TextFrame"]])
        for message in self.gui_messages:
            self.assertEqual(message.context["session"]["session_id"], session_id)
            self.assertEqual(message.context["skill_id"], SKILL_ID)

    def _check_converse_page(self, session_id):
        context = self._start_dictation(session_id)
        self._converse(context, "hello from the kitchen")
        self._assert_text_page_sent_to(session_id, "hello from the kitchen")

    def _check_stop_page(self, session_id):
        context = self._start_dictation(session_id)
        with tempfile.TemporaryDirectory() as fake_home:
            with patch("os.path.expanduser", return_value=fake_home), \
                    patch.object(self.skill, "speak_dialog"):
                self.skill.bus.emit(Message(f"{SKILL_ID}:stop_dictation.intent", {}, context))
        self._assert_text_page_sent_to(
            session_id, f"saved to {fake_home}/Documents/dictations/notes.txt")

    def test_converse_page_keeps_satellite_session(self):
        self._check_converse_page("satellite")

    def test_converse_page_keeps_default_session(self):
        self._check_converse_page("default")

    def test_stop_page_keeps_satellite_session(self):
        self._check_stop_page("satellite")

    def test_stop_page_keeps_default_session(self):
        self._check_stop_page("default")
