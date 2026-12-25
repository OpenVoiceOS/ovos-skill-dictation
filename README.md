# Dictation skill
<!-- agent-hint
covers: what the skill does, install, the main sentences, the configuration it reads
source: __init__.py, locale/en-US/, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) skill writes what you say to a text file. You start a dictation by voice, speak without a wake word, and end it by voice.

For audio recordings in place of text, see [ovos-skill-audio-recording](https://github.com/OpenVoiceOS/ovos-skill-audio-recording).

## Install

```bash
uv pip install --prerelease=allow ovos-skill-dictation
```

Without `--prerelease=allow` you get the stable release, which has fewer languages than these pages describe. Run the command in the environment that runs OpenVoiceOS, then restart OpenVoiceOS.

The skill needs a listener that obeys the `recognizer_loop:state.set` message, such as [ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener). The skill itself needs no network. Your speech-to-text plugin makes the text.

## What to say

| You say | Result | It answers |
| --- | --- | --- |
| "start dictation" | A dictation starts. | "dictation started" or "ok, i am ready for dictation" |
| "take a note named shopping list" | A dictation starts. The file is `shopping list.txt`. | "dictation started" or "ok, i am ready for dictation" |
| "stop dictation", during a dictation | The dictation ends. The skill writes the file. | "dictation stopped" |
| "end dictation", during a dictation | The sentence goes into the note. The dictation continues. | nothing |
| "end dictation", with no active dictation | No dictation ends. | "I am not dictating at this moment" |

During a dictation, a sentence that contains the word "abort", "disengage", "off", "offline" or "stop" ends it. For example, "turn off the lights" ends the dictation and does not go into the note. See [Voice commands](docs/voice-commands.md) for the words of each language.

The skill has sentences for 19 languages. For example, say "faz uma nota" (pt-PT), "démarre la dictée" (fr-FR) or "begin met dicteren" (nl-NL).

## Where the note goes

The skill writes the file to `~/Documents/dictations/` on the machine that runs the skill. It writes the file when the dictation ends. A file with the same file name is overwritten. Some characters of a spoken name change in the file name. See [The file](docs/dictation.md#the-file).

A stop command from a satellite ends its dictation but does not write the file. See [Stop commands](docs/dictation.md#stop-commands) and [issue #144](https://github.com/OpenVoiceOS/ovos-skill-dictation/issues/144).

## Settings

The skill has no settings. It reads two keys of `mycroft.conf` to select the listen mode after a dictation.

| Key | Default | Effect when `true` |
| --- | --- | --- |
| `listener.continuous_listen` | `false` | The listener returns to continuous mode. |
| `listener.hybrid_listen` | `false` | The listener returns to hybrid mode, if `continuous_listen` is `false`. |

## Documentation

| Page | What you get there |
| --- | --- |
| [Voice commands](docs/voice-commands.md) | The sentences that start a dictation and the words that end it, by language |
| [How a dictation works](docs/dictation.md) | The file, sessions, the screen, the listen mode, limits and bus messages |
| [OVOS technical manual: utility skills](https://openvoiceos.github.io/beta-technical-manual/skill-examples-utilities/) | This skill among the other utility skills of OpenVoiceOS |

## Credits

JarbasAI

## License

[Apache-2.0](LICENSE)
