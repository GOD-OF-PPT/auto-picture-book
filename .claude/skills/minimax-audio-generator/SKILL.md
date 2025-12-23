---
name: minimax-audio-generator
description: Generate high-quality Chinese audio using the MiniMax TTS API (Async V2). Use this skill when users request AI-generated voice-overs, audio narration, speech synthesis, or voice content creation. The skill handles asynchronous API task creation, status polling, and automatic audio file downloading to the project's /audio folder.
---

# MiniMax Audio Generator

## Overview

This skill enables audio generation using the MiniMax TTS API (model: `speech-2.6-hd`). It converts Chinese text into high-quality speech audio using an asynchronous workflow. The skill supports customizable voice characteristics, speed, pitch, and volume, saving the output as MP3 files in the project's `/audio` folder.

## When to Use This Skill

Use this skill when users request:
- "Generate voice-over for [text]"
- "Create audio narration for [content]"
- "Synthesize speech saying [dialogue]"
- "Generate voice for game character lines"
- Any request involving text-to-speech or voice generation

## Quick Start

### Prerequisites

1.  **MiniMax API Key**: The user must provide a valid API key.
    *   URL: https://platform.minimaxi.com/user-center/basic-information/interface-key
    *   Set as environment variable `MINIMAX_API_KEY` or pass via `--api-key`.

2.  **Python Dependencies**:
    ```bash
    pip install requests
    ```

### Basic Workflow

1.  **Receive user request** for audio generation.
2.  **Ensure API Key** is available (env var or argument).
3.  **Execute generation** using `minimax_tts.py`.
4.  **Wait for completion** (script automatically polls status).
5.  **Report results** with the generated file path.

## Audio Generation Tasks

### Single Audio Generation

Generate a single audio file from text.

**Example user request:**
> "Generate audio saying '真正的危险不是计算机开始像人一样思考，而是人开始像计算机一样思考。'"

**Script usage:**
```bash
python scripts/minimax_tts.py "真正的危险不是计算机开始像人一样思考，而是人开始像计算机一样思考。" \
    --voice "male-qn-qingse" \
    --output "danger_of_thinking.mp3"
```

### Parameters

| Parameter | Description | Default | Range / Options |
|-----------|-------------|---------|-----------------|
| `text` | **Required**. Text to synthesize (Chinese) | - | String |
| `--voice` | Voice Character ID | `male-qn-qingse` | See "Voice Characteristics" table |
| `--speed` | Speech speed | `1.0` | 0.5 - 2.0 |
| `--vol` | Volume | `10.0` | 0.1 - 10.0 |
| `--pitch` | Voice pitch | `1.0` | 0.1 - 2.0 |
| `--output` | Output filename | `output.mp3` | Filename (e.g., `test.mp3`) |
| `--output-dir` | Output directory | `project_root/audio` | Directory path |
| `--no-timestamp` | Disable filename timestamping | `False` | Flag |
| `--sample-rate` | Audio sample rate | `32000` | Integer |
| `--bitrate` | Audio bitrate | `128000` | Integer |
| `--format` | Audio format | `mp3` | `mp3` |
| `--channel` | Audio channels | `1` | `1` (Mono), `2` (Stereo) |

### Voice Characteristics

| Voice ID | Gender | Characteristics |
|----------|--------|-----------------|
| `male-qn-qingse` | Male | Clear, neutral tone (Default) |
| `male-qn-jingying` | Male | Energetic, dynamic |
| `female-shaonv` | Female | Young, gentle |
| `female-chengshu` | Female | Mature, steady |
| `presenter_male` | Male | Professional broadcaster |
| `presenter_female` | Female | Professional broadcaster |
| `audiobook_male_1` | Male | Storytelling style |
| `audiobook_female_1` | Female | Storytelling style |

## Script Details

### Location
`scripts/minimax_tts.py`

### Key Features
- **Async API V2**: Uses MiniMax's T2A Async V2 API (`/v1/t2a_async_v2`).
- **Automatic Polling**: Creates a task and polls (`/v1/query/t2a_async_query_v2`) until completion.
- **Auto Download**: Retrieves the content (`/v1/files/retrieve_content`) upon success.
- **Smart Paths**: Automatically detects project root and creates `/audio` directory.
- **Timestamping**: Appends timestamps to filenames to prevent overwrites (unless `--no-timestamp` is used).

### Workflow logic

1.  **Create Task**: Sends POST request with text and settings. Receives `task_id`.
2.  **Poll Status**: Checks status every `poll_interval` seconds (default: 2s).
3.  **Completion**: When status is "Success", retrieves `file_id`.
4.  **Download**: Downloads the binary content and saves to disk.

## Troubleshooting

### Common Issues

**"MINIMAX_API_KEY not found"**
- **Cause**: Environment variable is not set and no `--api-key` argument provided.
- **Fix**: Run `export MINIMAX_API_KEY=your_key` or add it to `.env`.

**"Task failed" / API Errors**
- **Cause**: Invalid parameters, quota exceeded, or content policy violation.
- **Fix**: Check the error message returned by the API. Verify `voice_id` and text content.

**"TimeoutError"**
- **Cause**: Task took longer than `max_wait` (default 300s) to complete.
- **Fix**: Increase wait time with `--max-wait 600` or check network connection.

**"Connection Error"**
- **Cause**: Network issues connecting to `api.minimaxi.com`.
- **Fix**: Check internet connection and firewall settings.

## Integration Examples

**Example 1: Simple Generation**
```bash
python scripts/minimax_tts.py "你好，世界"
# Output: /path/to/project/audio/output_20250117_120000.mp3
```

**Example 2: Custom Voice & Settings**
```bash
python scripts/minimax_tts.py "Welcome to the game" \
    --voice "female-chengshu" \
    --speed 0.8 \
    --vol 8.0 \
    --output "intro.mp3"
```
