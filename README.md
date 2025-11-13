# YouTube Video Summarizer

A Python CLI tool that extracts transcripts from YouTube videos and generates AI-powered summaries using OpenAI's GPT models.

## Features

- Extract transcripts from any YouTube video
- Automatic detection of available transcripts (manual, automatic, multiple languages)
- Intelligent transcript selection (auto-use single transcript, prompt when multiple available)
- AI-powered summaries using OpenAI API
- Customizable summary length and style
- Support for various YouTube URL formats

## Requirements

- Python 3.8+
- OpenAI API key

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd video-summarizer
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set your OpenAI API key:
```bash
export OPENAI_API_KEY='your-api-key-here'
```

## Usage

### Basic Usage

```bash
python summarizer.py <youtube-url>
```

Example:
```bash
python summarizer.py https://www.youtube.com/watch?v=dQw4w9WgXcQ
```

### Advanced Options

**Custom Summary Length:**
```bash
python summarizer.py <youtube-url> --max-length 600
```

**Bullet Point Format:**
```bash
python summarizer.py <youtube-url> --summary-style bullets
```

**Combined Options:**
```bash
python summarizer.py <youtube-url> --max-length 800 --summary-style bullets
```

### Supported URL Formats

The tool accepts multiple YouTube URL formats:
- `https://www.youtube.com/watch?v=VIDEO_ID`
- `https://youtu.be/VIDEO_ID`
- `https://www.youtube.com/embed/VIDEO_ID`
- Direct video ID: `VIDEO_ID`

## Command-Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `url` | positional | required | YouTube video URL or video ID |
| `--max-length` | integer | 400 | Maximum summary length in characters |
| `--summary-style` | choice | paragraphs | Summary format: `bullets` or `paragraphs` |

## How It Works

1. **Video ID Extraction**: Parses the YouTube URL to extract the video ID
2. **Transcript Detection**: Queries available transcripts (manual, automatic, different languages)
3. **Transcript Selection**:
   - Single transcript → automatically selected
   - Multiple transcripts → user prompted to choose
4. **Summary Generation**: Sends transcript to OpenAI API with specified parameters
5. **Output**: Displays formatted summary

## Examples

### Single Transcript (Automatic Selection)
```bash
$ python summarizer.py https://www.youtube.com/watch?v=example123
Processing video: example123
Using English (automatic) transcript

Fetching transcript...
Transcript length: 5234 characters

Generating paragraphs summary (max 400 chars)...

============================================================
SUMMARY
============================================================
This video discusses the fundamentals of machine learning...
============================================================
```

### Multiple Transcripts (User Selection)
```bash
$ python summarizer.py https://www.youtube.com/watch?v=example456

Processing video: example456

Multiple transcripts found:
  1. English (manual)
  2. English (automatic)
  3. Spanish (automatic)

Select transcript [1-3]: 1

Fetching transcript...
Transcript length: 8932 characters

Generating paragraphs summary (max 400 chars)...

============================================================
SUMMARY
============================================================
...
============================================================
```

## Error Handling

The tool handles various error scenarios:
- **Missing API Key**: Prompts to set `OPENAI_API_KEY` environment variable
- **Invalid URL**: Validates YouTube URL format
- **No Transcripts**: Notifies when video has no available transcripts
- **Disabled Transcripts**: Handles videos with disabled captions
- **Network Errors**: Graceful error messages for connectivity issues

## Project Structure

```
video-summarizer/
├── summarizer.py       # Main application
├── requirements.txt    # Python dependencies
├── .gitignore         # Git ignore rules
├── CLAUDE.md          # Technical documentation
└── README.md          # This file
```

## Dependencies

- **youtube-transcript-api**: Fetches YouTube video transcripts
- **openai**: OpenAI API client for GPT models

## Limitations

- Requires videos to have available transcripts (manual or automatic)
- Summary quality depends on transcript accuracy
- API usage costs apply (OpenAI charges per token)
- Rate limits apply based on your OpenAI API plan

## Future Enhancements

- Support for local LLM models (Ollama, LlamaCpp)
- Timestamp-based summaries
- Export summaries to files (PDF, Markdown, TXT)
- Batch processing of multiple videos
- Custom prompt templates
- Summary caching to avoid redundant API calls

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

This project is licensed under the BSD 2-Clause License - see the [LICENSE](LICENSE) file for details.

## Troubleshooting

### "No transcripts found"
Some videos may not have transcripts available. Try another video or check if captions are enabled on the YouTube video page.

### "OPENAI_API_KEY environment variable not set"
Make sure to export your API key:
```bash
export OPENAI_API_KEY='sk-...'
```

To make it permanent, add it to your `~/.bashrc` or `~/.zshrc` file.

### Rate Limit Errors
If you encounter rate limit errors, wait a few moments and try again, or check your OpenAI API usage limits.
