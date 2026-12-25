# How a dictation works
<!-- agent-hint
covers: the file, sessions, stop commands, the listen mode, the screen, limits and bus messages
source: __init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/voice-commands.md
-->

This page tells you what the skill does from the start of a dictation to its end. It also lists the limits that can lose text.

```mermaid
flowchart TD
    A[Start sentence] --> B[The skill answers]
    B --> C[Listener in continuous mode]
    C --> D{Next sentence}
    D -->|no end word| E[Add one line to the note]
    E --> D
    D -->|contains an end word| F[Restore the listen mode]
    F --> G[Write the file]
```

## Converse

The skill takes the sentences of a dictation through the converse stage of OpenVoiceOS. The default pipeline has this stage, `ovos-converse-pipeline-plugin`. Without it, the skill does not get the sentences.

OpenVoiceOS keeps a skill in the converse stage for a limited time after the last sentence that the skill took. The `skills.converse.timeout` key sets that time, with a default of 300 seconds. The skill does not extend it. After a longer silence, the converse stage gives the skill no more sentences. Each later sentence goes to the normal intents and not into the note. The dictation stays active and the listener stays in continuous mode. A sentence of `stop_dictation.intent` still reaches the skill through the normal intents. Say "stop dictation" to write the file with the text from before the silence.

## The file

- The folder is `~/Documents/dictations/` of the user that runs the skill. The skill makes the folder.
- The file has the extension `.txt`.
- With a name, the file name is the name that you said. Each `/`, `\` and null character in it becomes `-`. For example, the name "shopping/monday" gives `shopping-monday.txt`.
- Without a name, the file name is the Unix time of the start.
- If the name has only dots and spaces, the file name is the Unix time at which the skill writes the file.
- Each sentence is one line of the file.
- A file with the same file name is overwritten.
- The text stays in memory until the dictation ends. A restart of the skill during a dictation loses the text.

## Sessions and satellites

Each session has its own dictation. A HiveMind satellite has its own session, so a satellite user has a separate note. The sessions share the listen mode of the local device. See [Listen mode](#listen-mode). All the files go to the machine that runs the skill.

### Stop commands

The stop pipeline of OpenVoiceOS can end a dictation before the converse stage sees the sentence. "stop" and "stop everything" are such commands. The skill gives no spoken answer to them.

For the local device, which has the default session, the skill writes the file.

For any other session, such as a satellite, a stop command ends the dictation but does not write the file of that session. To write it, say "stop dictation" before you start another dictation. The skill answers "I am not dictating at this moment" and writes the file. See [issue #144](https://github.com/OpenVoiceOS/ovos-skill-dictation/issues/144).

When a stop command ends the dictation of such a session, it also acts on the local device. The skill sends the listen mode request with the default session, not with the session of the satellite. The local listener gets the request. If the local device has an active dictation, the skill ends it and writes its file. If the local device has a dictation that ended, the skill writes the text of that dictation again.

The listener of the satellite does not get that request. A satellite listener in continuous mode stays in that mode until the user says "stop dictation".

### A second start

A start sentence that arrives after the converse timeout reaches the start intent while the dictation is active. The skill answers "Dictation is already enabled" and discards the captured text. See [issue #73](https://github.com/OpenVoiceOS/ovos-skill-dictation/issues/73).

## Listen mode

At the start, the skill asks the listener for continuous mode. In this mode you speak without a wake word. At the end, the skill asks for the mode that your configuration gives, not for the mode that was active before the dictation.

| Configuration | Mode after a dictation |
| --- | --- |
| `listener.continuous_listen` is `true` | `continuous` |
| `listener.hybrid_listen` is `true` | `hybrid` |
| both are `false` (the default) | `wakeword` |

The first row that applies wins.

`ovos-dinkum-listener` on the local device obeys these requests from every session. When a satellite user starts a dictation, the local device also listens without a wake word. When that dictation ends, the local device returns to its configured mode, also in the middle of a local dictation.

## The screen

A screen is optional. During a dictation, the skill shows each captured sentence on the screen. When it writes the file, it shows the text "saved to" and the path of the file.

The skill sends each text page with the session of the user who dictates. `ovos-gui` 1.6.0a1 and later use that session to select the screen. An earlier release of `ovos-gui`, such as 1.3.4, ignores the session. It shows the text of a satellite user on the screen of the local device.

## Bus messages

The skill ID is `ovos-skill-dictation.openvoiceos`.

| Message | Direction | Data |
| --- | --- | --- |
| `recognizer_loop:state.set` | the skill sends it | `mode`: `continuous` at the start; `continuous`, `hybrid` or `wakeword` at the end |

The base classes of `ovos-workshop` handle the intent, converse and stop messages.

---
[← Prev](voice-commands.md) · [Home](index.md)
