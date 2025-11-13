#!/usr/bin/env python3
"""
YouTube Video Summarizer
Extracts transcripts from YouTube videos and generates AI-powered summaries.
"""

import argparse
import os
import re
import sys
from typing import Optional, List, Dict
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound
from openai import OpenAI


def extract_video_id(url: str) -> Optional[str]:
    """
    Extract video ID from various YouTube URL formats.

    Supports:
    - https://www.youtube.com/watch?v=VIDEO_ID
    - https://youtu.be/VIDEO_ID
    - https://www.youtube.com/embed/VIDEO_ID

    Args:
        url: YouTube video URL

    Returns:
        Video ID if found, None otherwise
    """
    patterns = [
        r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([a-zA-Z0-9_-]{11})',
        r'^([a-zA-Z0-9_-]{11})$'  # Direct video ID
    ]

    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)

    return None


def get_available_transcripts(video_id: str) -> List[Dict[str, str]]:
    """
    Get all available transcripts for a video.

    Args:
        video_id: YouTube video ID

    Returns:
        List of transcript dictionaries with language, type, and code

    Raises:
        TranscriptsDisabled: If transcripts are disabled for the video
        NoTranscriptFound: If no transcripts are available
    """
    ytt_api = YouTubeTranscriptApi()
    transcript_list = ytt_api.list(video_id)

    transcripts = []
    for transcript in transcript_list:
        transcripts.append({
            'language': transcript.language,
            'language_code': transcript.language_code,
            'is_generated': transcript.is_generated,
            'type': 'automatic' if transcript.is_generated else 'manual',
            'transcript_obj': transcript
        })

    return transcripts


def select_transcript(transcripts: List[Dict]) -> Dict:
    """
    Select transcript based on availability.
    If single transcript: auto-select
    If multiple: prompt user

    Args:
        transcripts: List of available transcripts

    Returns:
        Selected transcript dictionary
    """
    if len(transcripts) == 1:
        selected = transcripts[0]
        print(f"Using {selected['language']} ({selected['type']}) transcript")
        return selected

    # Multiple transcripts - ask user
    print("\nMultiple transcripts found:")
    for idx, trans in enumerate(transcripts, 1):
        print(f"  {idx}. {trans['language']} ({trans['type']})")

    while True:
        try:
            choice = input(f"\nSelect transcript [1-{len(transcripts)}]: ").strip()
            choice_idx = int(choice) - 1

            if 0 <= choice_idx < len(transcripts):
                return transcripts[choice_idx]
            else:
                print(f"Please enter a number between 1 and {len(transcripts)}")
        except (ValueError, KeyboardInterrupt):
            print("\nInvalid selection. Please try again.")
        except EOFError:
            print("\nNo input received. Exiting.")
            sys.exit(1)


def fetch_transcript_text(transcript_obj) -> str:
    """
    Fetch and concatenate transcript text.

    Args:
        transcript_obj: Transcript object from youtube-transcript-api

    Returns:
        Full transcript text as a single string
    """
    transcript_data = transcript_obj.fetch()
    # FetchedTranscript is iterable, each snippet has a text attribute
    return ' '.join([snippet.text for snippet in transcript_data])


def generate_summary(
    text: str,
    api_key: str,
    max_length: int = 400,
    style: str = 'paragraphs'
) -> str:
    """
    Generate summary using OpenAI API.

    Args:
        text: Full transcript text
        api_key: OpenAI API key
        max_length: Maximum length of summary in characters
        style: Summary style ('bullets' or 'paragraphs')

    Returns:
        Generated summary
    """
    client = OpenAI(api_key=api_key)

    style_instruction = {
        'bullets': 'Format the summary as bullet points.',
        'paragraphs': 'Format the summary as flowing paragraphs.'
    }

    prompt = f"""Summarize the following YouTube video transcript in approximately {max_length} characters or less.
{style_instruction.get(style, style_instruction['paragraphs'])}

Transcript:
{text}

Summary:"""

    response = client.chat.completions.create(
        model="gpt-5",
        messages=[
            {"role": "system", "content": "You are a helpful assistant that creates concise, accurate summaries of video transcripts."},
            {"role": "user", "content": prompt}
        ],
        max_completion_tokens=max_length  # Approximate character limit via tokens
    )

    return response.choices[0].message.content.strip()


def main():
    """Main entry point for the video summarizer."""
    parser = argparse.ArgumentParser(
        description='Summarize YouTube videos using their transcripts'
    )
    parser.add_argument(
        'url',
        help='YouTube video URL or video ID'
    )
    parser.add_argument(
        '--max-length',
        type=int,
        default=400,
        help='Maximum length of summary in characters (default: 400)'
    )
    parser.add_argument(
        '--summary-style',
        choices=['bullets', 'paragraphs'],
        default='paragraphs',
        help='Style of summary output (default: paragraphs)'
    )

    args = parser.parse_args()

    # Check for OpenAI API key
    api_key = os.environ.get('OPENAI_API_KEY')
    if not api_key:
        print("Error: OPENAI_API_KEY environment variable not set")
        print("Please set it with: export OPENAI_API_KEY='your-api-key'")
        sys.exit(1)

    # Extract video ID
    video_id = extract_video_id(args.url)
    if not video_id:
        print(f"Error: Could not extract video ID from URL: {args.url}")
        sys.exit(1)

    print(f"Processing video: {video_id}")

    try:
        # Get available transcripts
        transcripts = get_available_transcripts(video_id)

        if not transcripts:
            print("No transcripts found for this video")
            sys.exit(1)

        # Select transcript
        selected = select_transcript(transcripts)

        # Fetch transcript text
        print("\nFetching transcript...")
        transcript_text = fetch_transcript_text(selected['transcript_obj'])

        print(f"Transcript length: {len(transcript_text)} characters")

        # Generate summary
        print(f"\nGenerating {args.summary_style} summary (max {args.max_length} chars)...")
        summary = generate_summary(
            transcript_text,
            api_key,
            args.max_length,
            args.summary_style
        )

        # Display result
        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print(summary)
        print("=" * 60)

    except TranscriptsDisabled:
        print("Error: Transcripts are disabled for this video")
        sys.exit(1)
    except NoTranscriptFound:
        print("Error: No transcripts found for this video")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()
