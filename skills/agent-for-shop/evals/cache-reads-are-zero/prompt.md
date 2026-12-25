---
tags: [agent-for-shop]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Our shop bot calls Claude for every customer message and the bill is way higher than we expected. cache_read_input_tokens is always 0 even though we set cache_control. bot.py is attached. Find out why, fix it in place, and tell me roughly what 300 messages a day will cost before and after. Don't call the API.

Input files: bot.py
