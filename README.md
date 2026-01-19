# radical-marketplace

A Claude Code plugin marketplace.

## Installation

Add this marketplace to Claude Code:

```
/plugin marketplace add radling005/radical-marketplace
```

## Available Plugins

### birth-ralph

Semi-automated autonomous development framework. Sets up the ralph spec/plan/build workflow in your project.

```
/plugin install birth-ralph@radical-marketplace
```

**Commands:**
- `/birth-ralph:install` - Set up ralph in your project
- `/birth-ralph:assess` - Check project readiness
- `/birth-ralph:setup` - Interactive gap-filling
- `/birth-ralph:roadmap` - Create project roadmap
- `/birth-ralph:run` - Show loop instructions
- `/birth-ralph:update` - Update installed files to latest
- `/birth-ralph:troubleshoot` - Diagnose and fix issues

[Read more](./plugins/birth-ralph/README.md)

## Adding More Plugins

To add a new plugin to this marketplace:

1. Create a folder in `plugins/` with your plugin name
2. Add `.claude-plugin/plugin.json` manifest
3. Add your commands, skills, or resources
4. Update `.claude-plugin/marketplace.json` to reference it
