# Summer Pockets REFLECTION BLUE — Japanese-only Steam hook

[![Discord](https://img.shields.io/discord/754001738184392704?logo=discord&label=Discord)](https://characterdictionary.tokyo/discord)

A community guide for extracting **Japanese-only text** from the Windows Steam release of **Summer Pockets REFLECTION BLUE** with LunaTranslator.

In the tested setup, the default LucaSystem hook combined Japanese and Chinese in one stream. This custom hook separates the renderer streams, allowing Japanese to be selected on its own. It uses a module-relative address instead of a session-specific absolute address.

**Tested on game version 1.4.2.1 with LunaTranslator 10.16.0.3, on 31 August 2026.** This is a build-specific workaround, not a universal hook or an official patch. No game files, saves, captured dialogue, or memory dumps are included.

## Hook codes

### Tested executable name: `SummerPocketsRB.real.exe`

```text
HQN-24:-1C@20C217:SummerPocketsRB.real.exe
```

The live test used a setup where the actual game executable was named `SummerPocketsRB.real.exe` behind a launcher. Attach to the game process, not that launcher.

### If your actual game module is named `SummerPocketsRB.exe`

```text
HQN-24:-1C@20C217:SummerPocketsRB.exe
```

This second code changes **only the module name**. It is a conditional adaptation for the same underlying binary build and was **not separately runtime-tested**. Use the name of your actual loaded game module; **do not rename game files to follow this guide**. A matching filename or version number alone does not establish compatibility.

## Setup in LunaTranslator

1. Save your game and back up your Luna configuration before experimenting with hooks.
2. Start the game, load a save, and enable **HOOK** as Luna's text source.
3. Open **Select Game** and attach to the actual running game process. If a launcher and a `.real.exe` process both exist, select the latter.
4. Open **Select Text**, paste the appropriate code into the **custom hook-code field** beside the `+` button, and press `+`. This is not the text-search field.
5. Advance a line or two normally. New `UserHook` entries should appear. The numeric suffix in `UserHook1`, `UserHook2`, etc. is not a reliable identifier.
6. Enable **Show** only for the entry containing Japanese. Turn **Show** off for the mixed LucaSystem stream and the Chinese entry. Keep **all Embedded switches off**; this guide is for extraction, not replacing text inside the game.
7. Save Luna's configuration. In the tested version, **Hotkey Settings → General → Save configuration immediately** can be assigned a shortcut. Inserting a code without selecting its text stream is insufficient to record it for later automatic insertion; see the [official HOOK settings documentation](https://docs.lunatranslator.org/en/hooksettings.html).

The following split-context suffixes were observed in the tested build. Widen the **HOOK** column if necessary to see the context:

| Stream | Last four hexadecimal digits of split context | Select Show? |
| --- | --- | --- |
| Japanese | `2518` | Yes, after checking the actual text |
| Chinese | `3478` | No |

These are **observations for the tested build**, not language identifiers guaranteed for every installation. Check the captured text rather than selecting a row solely by its position or suffix.

## Optional speaker-tag and ruby cleanup

The raw custom-hook stream can contain `@speaker@` tags and ruby markup such as `$[base$/reading$]`. To keep the base text while removing those tags, add these **String Replacement** rules in order, with **Regex enabled**, **Case sensitive disabled**, and **Full Word Match disabled**:

| Original Content | Replace With |
| --- | --- |
| `\$\[([^$]*)\$/[^$]*\$\]` | `\1` |
| `@[^@]*@` | Leave the replacement field empty |

Use **Game Settings → Text Processing** so this affects only this game. Turning off **Follow Default** replaces that game's inherited processing pipeline: retain any existing normalization or other processing rules you still need, then add String Replacement. Apply the replacement changes and save the configuration.

The second rule removes speaker labels as well as other `@…@` tags. Omit or adapt it if you want to retain the speaker. These rules target the tag formats handled by the [upstream LucaSystem filter](https://github.com/HIllya51/LunaTranslator/blob/v10.16.0.3/src/NativeImpl/LunaHook/LunaHook/engine64/lucasystem.cpp); they are not a promise to handle every formatting construct.

Synthetic example, **not dialogue from the game**:

```text
Before: @話者@今日は$[日本語$/にほんご$]です。
After:  今日は日本語です。
```

The [JSON rule reference](cleanup-rules.json) and [small tests](tests/test_cleanup.py) contain the same patterns. The JSON is **not a complete Luna configuration or a one-click import**; do not overwrite your configuration with it.

After changing processing, advance to another line or use Luna's **Manual Execution** button to reprocess the current text. The raw Select Text preview can still show tags; check the processed output. Do not try to remove Chinese by deleting CJK characters: Japanese uses many of the same kanji.

## Compatibility and verification

| Item | Tested value |
| --- | --- |
| Release | Steam, Windows x64 / LucaSystem |
| Game file/product version | `1.4.2.1` |
| Actual game module | `SummerPocketsRB.real.exe` |
| LunaTranslator | `10.16.0.3` |
| Verification date | `2026-08-31` |

SHA-256 of the tested game executable:

```text
CF1F051902B8B64B0B9A20C95F44396C1999BEE614B5515589466C87209CA0DD
```

To compare your own file, run PowerShell with your actual executable path:

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath 'C:\path\to\SummerPocketsRB.exe'
```

**Verified:** Japanese and Chinese separated during one running game session; Japanese-only selection; speaker-tag removal in live processed output; saved hook selection and automatic-insertion configuration.

**Not verified:** a full game/PC restart, every route or UI text type, a different binary build, or the normal-filename variant above. This guide does not cover the older SiglusEngine release or console/emulator versions. Different updates, patches, or layouts can invalidate the address and context observations.

### Why the address is not tied to one launch

Read-only inspection of the tested process identified `20C217` as a call site where `RDX` holds the UTF-16 text and `RCX` identifies the renderer. The hook reads that text and splits by renderer. `N` suppresses the ordinary stack context at this mid-function location. The register notation is defined by Luna's [H-code parser](https://github.com/HIllya51/LunaTranslator/blob/v10.16.0.3/src/NativeImpl/LunaHook/include/hookcode.cpp) and [register layout](https://github.com/HIllya51/LunaTranslator/blob/v10.16.0.3/src/NativeImpl/LunaHook/include/types.h).

The Japanese renderer was a static object at module-relative offset `1512518`. Luna 10.16.0.3's [selection-matching code](https://github.com/HIllya51/LunaTranslator/blob/v10.16.0.3/src/LunaTranslator/textio/textsource/texthook.py) compares the low 16 bits of both contexts. For this layout, relocating the module on a 64-KiB boundary preserves `2518`. This is why the saved selection is **designed to survive ASLR**; it is not a substitute for a restart test or protection against game updates.

## Troubleshooting and older codes

- **No UserHook text:** check the actual process/module name, load a save, advance a line, and compare the executable build. Insertion success alone does not prove that a hook is correct.
- **Japanese plus Chinese still appears:** ensure only the Japanese custom stream has Show enabled. Leaving the mixed built-in stream enabled can reintroduce both languages.
- **Garbled text or a sender error:** remove the failing custom hook and check compatibility. Do not keep trying arbitrary addresses or assume changing the code page repairs a bad pointer.
- **The selection is missing next launch:** verify that the custom code and selected Japanese stream were saved. Recheck the text/context after any update; restart persistence has not been independently tested here.
- **Older `HQ28` advice:** `HQ28@139080:SummerPocketsRB.exe` is an older module-relative code associated with reports of the absolute address `HQ28@7FF6A9389080`. It is **not recommended here**: inspection of the tested build found that its stack slot is caller scratch space, not a guaranteed Japanese text pointer. “Generic address” does not mean “valid for every build.”

If you report compatibility, include the game version, executable SHA-256, Luna version, module **basename**, exact hook code, and whether a restart was tested. Do not upload executables, saves, full configuration files, personal paths, API keys, memory dumps, or story spoilers.

## Checks and license

The optional rule checks need only Python's standard library and do not attach to the game or change Luna settings:

```console
python -m unittest discover -s tests -v
```

These independently written notes and synthetic examples are [MIT-licensed](LICENSE). LunaTranslator and the game remain subject to their own licenses and rights. This repository is unofficial and is not affiliated with the game developers or LunaTranslator's maintainers.
