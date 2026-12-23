# Mindsay Skills

Build and maintain your [Mindsay](https://mindsay.ai) knowledge base and help center by asking Claude.

*[Lire cette page en français](README.md)*

## Install

In Claude Code:

```
/plugin marketplace add garyjhn/mindsay-skills
/plugin install mindsay@mindsay-skills
```

With another tool that supports skills:

```bash
npx skills add garyjhn/mindsay-skills
```

To install by hand, copy **every** folder in `skills/` to `~/.claude/skills/`: some skills rely on their neighbours.

### Connect your Mindsay workspace

1. In Mindsay, go to **Paramètres › Intégrations › Clés API** (Settings › Integrations › API keys) and create a key with only the permissions you need.
2. Write it yourself in `~/.config/mindsay/.env`, never in the conversation:
   ```
   MINDSAY_API_KEY=msk_…
   ```
3. Ask Claude: "List my Mindsay knowledge bases."

## Skills

| Skill | What you get | Try asking |
| --- | --- | --- |
| [mindsay-article-writer](skills/mindsay-article-writer/SKILL.md) | A clear, well-composed article that uses the right editor blocks | "Write an article on changing a delivery address" |
| [mindsay-knowledge-base](skills/mindsay-knowledge-base/SKILL.md) | Articles read, edited, organized and published | "Change 48 hours to 72 hours in the Delivery article" |
| [mindsay-external-source](skills/mindsay-external-source/SKILL.md) | The useful pages of your website, clean and in sync | "Sync the Delivery pages of our website" |
| [mindsay-knowledge-audit](skills/mindsay-knowledge-audit/SKILL.md) | Outdated, duplicate and conflicting articles, each with the sentence that proves it | "Clean up our knowledge base" |
| [mindsay-knowledge-gaps](skills/mindsay-knowledge-gaps/SKILL.md) | The articles to write first, based on real customer requests | "Here is a ticket export: which articles are we missing?" |
| [mindsay-change-rollout](skills/mindsay-change-rollout/SKILL.md) | One change applied everywhere, with a before and after for each sentence | "Returns go from 30 to 45 days, update the whole base" |
| [mindsay-help-center-setup](skills/mindsay-help-center-setup/SKILL.md) | A branded help center draft, built from your website | "Create our help center from our website" |
| [mindsay-help-center-design](skills/mindsay-help-center-design/SKILL.md) | A custom design with guided journey pages | "Redesign our help center" |
| [mindsay-help-center-clone](skills/mindsay-help-center-clone/SKILL.md) | Your current help center copied into Mindsay | "Migrate this help center to Mindsay" |
| [mindsay-help-center-review](skills/mindsay-help-center-review/SKILL.md) | A scored report with evidence and fixes | "Review our help center, be picky" |
| [mindsay-api](skills/mindsay-api/SKILL.md) | Bases, sections, access rules and bulk imports | "Create a base with three sections, then import these articles" |

## Safety

- **Drafts first.** Nothing goes live without your approval.
- **Backups.** An article is saved before it is edited or deleted.
- **Your key stays on your computer**, in its own file. Limit its permissions.
- **Try the new skills on a test base first**: `mindsay-knowledge-audit`, `mindsay-knowledge-gaps` and `mindsay-change-rollout` are recent.
- **Always review** content before publishing it: AI can make mistakes.

The skills and the [Mindsay documentation](https://app.mindsay.io/fr/docs) are written in French. Claude follows them in whichever language you use.

Questions or bugs? [Open an issue](https://github.com/garyjhn/mindsay-skills/issues). Never include a key or private content.

## License

[MIT](LICENSE): use, change and share these skills freely, as long as you keep the license notice. The Mindsay name and logo are not covered.
