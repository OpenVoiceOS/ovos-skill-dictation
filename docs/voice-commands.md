# Voice commands
<!-- agent-hint
covers: the sentences that start and end a dictation, by language
source: __init__.py, locale/
generated: no
verify: python3 docs/check_examples.py
see: docs/dictation.md
-->

This page tells you what to say to start and to end a dictation. A sentence has a different effect during a dictation than at other times.

## Start a dictation

With no active dictation, each of these sentences starts a dictation.

| You say | File name |
| --- | --- |
| "start dictation" | the time of the start |
| "begin taking notes" | the time of the start |
| "turn on dictation mode" | the time of the start |
| "i need to dictate something" | the time of the start |
| "start dictation named meeting notes" | `meeting notes.txt` |
| "take a note as grocery list" | `grocery list.txt` |

The name is free text. Some characters change in the file name. See [The file](dictation.md#the-file). The file `locale/<lang>/intents/name.entity` gives the intent engine example titles, such as "shopping list" and "journal". It is not a closed list: the title "homework" fills the name too.

The skill answers "dictation started" or "ok, i am ready for dictation".

## End a dictation

A dictation ends in two ways:

- You say a sentence that contains an end word of your language. The table below lists the words.
- You give a stop command to OpenVoiceOS, such as "stop". See [How a dictation works](dictation.md#stop-commands).

The skill looks for an end word anywhere in the sentence. It ignores case, accents and punctuation. It looks for whole words only. The sentence with the end word does not go into the note.

Some end words are common words. In pt-PT, "para" ends a dictation. In de-DE, "aus" ends it. In nl-NL, "uit" ends it. In sv-SE, "av" ends it. In en-US, "off" ends it.

The sentences in `stop_dictation.intent` do not all contain an end word. During a dictation, a sentence without an end word goes into the note.

| You say | During a dictation | With no active dictation |
| --- | --- | --- |
| "stop dictation" | ends it | "I am not dictating at this moment" |
| "stop taking notes" | ends it | "I am not dictating at this moment" |
| "end dictation" | goes into the note | "I am not dictating at this moment" |
| "cancel dictation" | goes into the note | "I am not dictating at this moment" |
| "i have finished dictating" | goes into the note | "I am not dictating at this moment" |

The column "During a dictation" is true until the converse timeout. After a longer silence, these sentences reach the normal intents. The stop intent of this skill then ends the dictation. See [How a dictation works](dictation.md#converse).

## Languages

Each language has its own start sentences and end words. The skill uses the lists of the session language.

| Language | A sentence that starts a dictation | Words that end a dictation |
| --- | --- | --- |
| pt-PT | faz uma nota | `aborta`, `desativa`, `desliga`, `offline`, `para` |
| pt-BR | começar o ditado | `aborte`, `desabilite`, `desconecte`, `desligue`, `pare` |
| es-CO | Comienza a tomar dictado | `abortar`, `apagado`, `desconectado`, `desconectar`, `detener` |
| fr-FR | démarre la dictée | `annule`, `arrête`, `stop` |
| it-IT | avvia la dettatura | `finisci`, `offline`, `spegni`, `stop`, `termina` |
| de-DE | ich möchte etwas diktieren | `abbrechen`, `aufhören`, `aus`, `offline`, `stopp`, `stoppen`, `stoppe` |
| nl-NL | begin met dicteren | `afbreken`, `uitschakelen`, `uit`, `offline`, `stop` |
| da-DK | aktiver diktat | `afbryde`, `koble fra`, `offline`, `slukket`, `stop` |
| kab | ari-d tazmilt | `sefsex`, `sens`, `sexsi`, `offline`, `seḥbes` |
| hi-IN | not supported | not supported |
| bn-IN | not supported | not supported |
| mwr | not supported | not supported |
| ca-ES | activa el dictat | `apagat`, `avortar`, `desenganxar`, `fora de línia`, `parar` |
| en-US | start dictation | `abort`, `disengage`, `off`, `offline`, `stop` |
| es-ES | Comienza a tomar dictado | `abortar`, `apagado`, `desconectado`, `desconectar`, `detener` |
| eu-ES | aktibatu diktaketa | `-etik`, `-tik`, `bertan behera utzi`, `desaktibatu`, `gelditu`, `offline` |
| fa-IR | شروع دیکته | `لغو`, `بس کن`, `خارج`, `آفلاین`, `توقف` |
| gl-ES | activar ditado | `desactivar`, `desconectado`, `deter`, `parar`, `sen conexión` |
| oc-FR | vòli dictar | `abandonar`, `desengatjar`, `atudat`, `fòra linha`, `arrestar` |
| pl-PL | rozpocznij dyktację | `przerwij`, `wyłączanie`, `wyłączone`, `Odłączony`, `zatrzymaj` |
| ru-RU | начать диктовку | `Отмена`, `Выключить`, `выключено`, `Стой.` |
| sv-SE | gör en anteckning | `avbryt`, `avaktivera`, `av`, `offline`, `stopp` |

The folder `locale/<lang>/intents/` holds all the sentences of a language, and the file `stop_keyword.voc` there holds its end words.

---
[Home](index.md) · [Next →](dictation.md)
