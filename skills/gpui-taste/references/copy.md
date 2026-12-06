# Copy

Interface words are architecture. Write the product's vocabulary once (objects, destinations,
commands, states, outcomes) and use it everywhere. The Kit Design Guides "Interface language"
section is normative; this page is the working checklist and the slop list the linter uses.

## Form

- Sentence case: `Reset layout`, never `Reset Layout`. Proper nouns and acronyms keep their case.
  One exception, which the Kit Design Guides allow: items in the native macOS menu bar
  (`cx.set_menus`) take title case, `New Window`, as every Mac menu does. Use it for the whole
  menu bar, in both systems, and nowhere else: in-window menus, context menus, buttons and the
  Windows and Linux menu bar stay in sentence case. An app that builds one menu list for every OS
  picks each label with `menu_label` in `platform.md`.
- Labels, buttons, menu items, tabs, headings, placeholders and short states take no final period.
  Full explanatory, warning and error sentences do.
- `…` (one character) on every command that opens a dialog, sheet or window, or needs more input:
  `Export…`, `Settings…`. Never `...`.
- No exclamation marks in routine success or failure. No `please`. No "successfully".
- ALL CAPS only for two-to-eight-character statuses, eyebrows and acronyms, never on buttons.

## Words

| Role | Use | Not |
| --- | --- | --- |
| destination, object | nouns: `Users`, `Orders`, `Appearance` | `User Management`, `Orders Page`, `Appearance Settings` inside Settings |
| command | verbs: `Save`, `Duplicate`, `Export…` | `Click to save`, `Perform export`, `Confirm deletion` |
| state | adjectives or short phrases: `Offline`, `Up to date`, `Pending review` | `The system is currently offline` |
| leave without committing | `Cancel` | `Close`, `Dismiss`, `No` |
| acknowledge information | `OK` or `Done` | `Confirm operation`, `Got it!` |
| destructive result | the verb: `Delete`, `Discard changes`, `Remove from group` | `Yes`, `Sure`, `Confirm deletion` |
| complex consent with no accurate result verb | `Confirm`, with the dialog naming the commitment | `Yes`, `Sure` |

Longer is right only when it exposes a consequence or separates two choices a user could confuse:
`Delete from this group` beside `Delete everywhere`.

## Dialogs

Title names the decision: `Delete “Roadmap”?`. Body adds only scope, consequence or recovery that
the title does not carry; often nothing. Actions: `Cancel` and the result verb. Destructive
styling goes on the destructive verb, not in place of precise wording.

## Errors and results

Say what happened, then the next step: `Couldn’t save. Check your connection and try again.` No
error codes in the sentence (a `Details` disclosure may hold them). Success feedback only when the
result is not visible: a saved document that visibly becomes saved needs no toast.

## Empty states

What will appear here and the action that creates it: `No invoices yet` / `Invoices you create or
import appear here.` / `New invoice…`. A filtered list says `No results for “x”` with `Clear
filter`.

## Slop list

The linter fails these in string literals: `welcome back`, `supercharge`, `seamless`,
`effortless`, `revolutionary`, `next-gen`, `cutting-edge`, `empower…`, `elevate your workflow`
(or experience, productivity, business, team), `lorem ipsum`, `magical`, `ai-powered`,
`smart … for everyone`, `TODO:`, `FIXME:`, and a string that is only `placeholder`. It reads
`format!` and `t!` strings too. It warns on `!` at the end of a sentence and on `...`.

`Oops` and `Something went wrong` without a cause are lint FAILs. Also avoid, by review: `Are you
sure you want to…`, `Would you like to…`, `Please note that…`, `Get started` as the only action, `Manage` as a
destination, hedges like `simply`, `just`, `easily`.

## Lexicon

Keep a table in DESIGN.md: object or command, the one term, the terms it replaces. Toolbar, menu,
context menu, dialog, command palette and docs use the same word. Review copy in the rendered
window, not in a strings file: neighbours reveal repetition.

## Localisation

Write each language, do not translate shape: `Users` may be the right English for a concept that
expands to three words elsewhere. Keep API names and identifiers in code form. Design for
expansion: no control sized from one English label; truncation only with a tooltip path.
