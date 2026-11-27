# Configuration

`scripts/mi.py config` resolves settings in this order (first file found wins, keys merge on top of defaults):

1. `--config <file>` argument
2. `MI_CONFIG` environment variable
3. `.market-intel.json` in the current directory or any parent directory
4. `~/.market-intel.json`
5. Built-in defaults

```json
{
  "research_root": "market-research",
  "report_language": "",
  "profile": {
    "who": "",
    "team_size": "",
    "experience": "",
    "budget": "",
    "goals": [],
    "constraints": []
  },
  "module_paths": [],
  "integrations": {
    "prefer": [],
    "avoid": []
  }
}
```

| Key | Meaning |
|---|---|
| `research_root` | Where studies are written. Relative paths resolve against the config file's folder (or the current directory when using defaults). |
| `report_language` | Language of user-facing reports (`tr`, `en`, …). Empty = the language of the request. |
| `profile` | Who the research is for. Feasibility, scoring and recommendations use it (a solo beginner and a funded studio get different answers). Keep private details here, not in study files. |
| `module_paths` | Extra folders containing modules (each module is a subfolder with `MODULE.md`). Lets anyone add modules without touching this skill. |
| `integrations.prefer` / `avoid` | Skill names to prefer or never invoke, overriding the defaults in integrations.md. |

Never put API keys or passwords in this file. Integrations that need keys read them from their own setup.
