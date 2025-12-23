#!/usr/bin/env python3
"""
MiniMax Text-to-Speech Generator (Unified Version)

This script provides a complete workflow for generating audio using MiniMax TTS API:
1. Create a TTS task
2. Automatically poll for task completion
3. Download the generated audio file

Usage:
    python scripts/minimax_tts.py "你好，世界！" --voice "male-qn-qingse" --output "hello.mp3"
    python scripts/minimax_tts.py "文本内容" --voice "female-shaonv" --speed 0.8 --pitch 2

Requirements:
    - MINIMAX_API_KEY environment variable must be set
    - pip install requests

Author: Auto-generated for MiniMax Audio Generator Skill
Ap_key: eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJHcm91cE5hbWUiOiLpq5jnmbsiLCJVc2VyTmFtZSI6IumrmOeZuyIsIkFjY291bnQiOiIiLCJTdWJqZWN0SUQiOiIyMDAxMTg0OTk2OTI4MjY2NTU2IiwiUGhvbmUiOiIxMzgyMzkzODUzMSIsIkdyb3VwSUQiOiIyMDAxMTg0OTk2OTE5ODc3OTQ4IiwiUGFnZU5hbWUiOiIiLCJNYWlsIjoiIiwiQ3JlYXRlVGltZSI6IjIwMjUtMTItMTcgMjE6Mjg6MTEiLCJUb2tlblR5cGUiOjEsImlzcyI6Im1pbmltYXgifQ.oR5aYnLMA1fzPk9OnvrWbRCJ5ltcMDVy0I0gqmGRscevixQhD-3nMz8QEzeIOoEk-N3x_rJ_1C7yQ14lXB5U8Ukfl30i2MUi5mtz8A65QD59pYYrBAYupB-PYJNIKL8MdDAhGlI8jBUeLv-3-68jTrKVMdCNLZG7Rc2kt-AlSsyyJJ8xoCD4hynqNoV7UO2FkN1UG9qPAWGuIa7zkOn1Z4j7JIwNfyi_K3WxQK4pyRUIgQaATgsYw_CutJLvUjDVucDwkdwMNhchGo5NQmt6y6ydmqr2_5ZhgnJirZlAUBtmmZUKKVkeqqRUEADnB3HVzuJt8ebEek40bFySiT46yw
"""

import requests
import json
import os
import sys
import argparse
import time
from pathlib import Path
from datetime import datetime


class MiniMaxTTS:
    """MiniMax Text-to-Speech API Client"""

    API_BASE = "https://api.minimaxi.com"
    CREATE_ENDPOINT = "/v1/t2a_async_v2"
    QUERY_ENDPOINT = "/v1/query/t2a_async_query_v2"
    DOWNLOAD_ENDPOINT = "/v1/files/retrieve_content"

    # Voice ID options
    VOICES = {
        # 中文 (普通话) - 基础音色
        "male-qn-qingse": "青涩青年音色",
        "male-qn-jingying": "精英男声",
        "male-qn-badao": "霸道青年音色",
        "male-qn-daxuesheng": "青年大学生音色",
        "female-shaonv": "少女音色",
        "female-yujie": "御姐音色",
        "female-chengshu": "成熟女性音色",
        "female-tianmei": "甜美女性音色",
        
        # 中文 (普通话) - 精品音色
        "male-qn-qingse-jingpin": "青涩青年音色-beta",
        "male-qn-jingying-jingpin": "精英青年音色-beta",
        "male-qn-badao-jingpin": "霸道青年音色-beta",
        "male-qn-daxuesheng-jingpin": "青年大学生音色-beta",
        "female-shaonv-jingpin": "少女音色-beta",
        "female-yujie-jingpin": "御姐音色-beta",
        "female-chengshu-jingpin": "成熟女性音色-beta",
        "female-tianmei-jingpin": "甜美女性音色-beta",
        
        # 中文 (普通话) - 特色音色
        "clever_boy": "聪明男童",
        "cute_boy": "可爱男童",
        "lovely_girl": "萌萌女童",
        "cartoon_pig": "卡通猪小琪",
        "bingjiao_didi": "病娇弟弟",
        "junlang_nanyou": "俊朗男友",
        "chunzhen_xuedi": "纯真学弟",
        "lengdan_xiongzhang": "冷淡学长",
        "badao_shaoye": "霸道少爷",
        "tianxin_xiaoling": "甜心小玲",
        "qiaopi_mengmei": "俏皮萌妹",
        "wumei_yujie": "妩媚御姐",
        "diadia_xuemei": "嗲嗲学妹",
        "danya_xuejie": "淡雅学姐",
        
        # 中文 (普通话) - 角色与场景
        "Chinese (Mandarin)_Reliable_Executive": "沉稳高管",
        "Chinese (Mandarin)_News_Anchor": "新闻女声",
        "Chinese (Mandarin)_Mature_Woman": "傲娇御姐",
        "Chinese (Mandarin)_Unrestrained_Young_Man": "不羁青年",
        "Arrogant_Miss": "嚣张小姐",
        "Robot_Armor": "机械战甲",
        "Chinese (Mandarin)_Kind-hearted_Antie": "热心大婶",
        "Chinese (Mandarin)_HK_Flight_Attendant": "港普空姐",
        "Chinese (Mandarin)_Humorous_Elder": "搞笑大爷",
        "Chinese (Mandarin)_Gentleman": "温润男声",
        "Chinese (Mandarin)_Warm_Bestie": "温暖闺蜜",
        "Chinese (Mandarin)_Male_Announcer": "播报男声",
        "Chinese (Mandarin)_Sweet_Lady": "甜美女声",
        "Chinese (Mandarin)_Southern_Young_Man": "南方小哥",
        "Chinese (Mandarin)_Wise_Women": "阅历姐姐",
        "Chinese (Mandarin)_Gentle_Youth": "温润青年",
        "Chinese (Mandarin)_Warm_Girl": "温暖少女",
        "Chinese (Mandarin)_Kind-hearted_Elder": "花甲奶奶",
        "Chinese (Mandarin)_Cute_Spirit": "憨憨萌兽",
        "Chinese (Mandarin)_Radio_Host": "电台男主播",
        "Chinese (Mandarin)_Lyrical_Voice": "抒情男声",
        "Chinese (Mandarin)_Straightforward_Boy": "率真弟弟",
        "Chinese (Mandarin)_Sincere_Adult": "真诚青年",
        "Chinese (Mandarin)_Gentle_Senior": "温柔学姐",
        "Chinese (Mandarin)_Stubborn_Friend": "嘴硬竹马",
        "Chinese (Mandarin)_Crisp_Girl": "清脆少女",
        "Chinese (Mandarin)_Pure-hearted_Boy": "清澈邻家弟弟",
        "Chinese (Mandarin)_Soft_Girl": "软软女孩",
        
        # 中文 (粤语)
        "Cantonese_ProfessionalHost（F)": "专业女主持 (粤语)",
        "Cantonese_GentleLady": "温柔女声 (粤语)",
        "Cantonese_ProfessionalHost（M)": "专业男主持 (粤语)",
        "Cantonese_PlayfulMan": "活泼男声 (粤语)",
        "Cantonese_CuteGirl": "可爱女孩 (粤语)",
        "Cantonese_KindWoman": "善良女声 (粤语)",
        
        # 英文
        "Santa_Claus": "Santa Claus",
        "Grinch": "Grinch",
        "Rudolph": "Rudolph",
        "Arnold": "Arnold",
        "Charming_Santa": "Charming Santa",
        "Charming_Lady": "Charming Lady",
        "Sweet_Girl": "Sweet Girl",
        "Cute_Elf": "Cute Elf",
        "Attractive_Girl": "Attractive Girl",
        "Serene_Woman": "Serene Woman",
        "English_Trustworthy_Man": "Trustworthy Man",
        "English_Graceful_Lady": "Graceful Lady",
        "English_Aussie_Bloke": "Aussie Bloke",
        "English_Whispering_girl": "Whispering girl",
        "English_Diligent_Man": "Diligent Man",
        "English_Gentle-voiced_man": "Gentle-voiced man",
        
        # 日文
        "Japanese_IntellectualSenior": "Intellectual Senior",
        "Japanese_DecisivePrincess": "Decisive Princess",
        "Japanese_LoyalKnight": "Loyal Knight",
        "Japanese_DominantMan": "Dominant Man",
        "Japanese_SeriousCommander": "Serious Commander",
        "Japanese_ColdQueen": "Cold Queen",
        "Japanese_DependableWoman": "Dependable Woman",
        "Japanese_GentleButler": "Gentle Butler",
        "Japanese_KindLady": "Kind Lady",
        "Japanese_CalmLady": "Calm Lady",
        "Japanese_OptimisticYouth": "Optimistic Youth",
        "Japanese_GenerousIzakayaOwner": "Generous Izakaya Owner",
        "Japanese_SportyStudent": "Sporty Student",
        "Japanese_InnocentBoy": "Innocent Boy",
        "Japanese_GracefulMaiden": "Graceful Maiden",

        # Legacy mappings
        "presenter_male": "男主播",
        "presenter_female": "女主播",
        "audiobook_male_1": "男有声书1",
        "audiobook_female_1": "女有声书1",
    }

    def __init__(self, api_key=None):
        """Initialize TTS client with API key"""
        self.api_key = api_key or os.environ.get("MINIMAX_API_KEY")
        if self.api_key:
            self.api_key = self.api_key.strip()
        
        if not self.api_key:
            raise ValueError(
                "MINIMAX_API_KEY not found. Please set it as environment variable or pass it to the constructor.\n"
                "Get your API key from: https://platform.minimaxi.com/user-center/basic-information/interface-key"
            )

        self.headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }

    def create_task(self, text, voice_id="male-qn-qingse", speed=1.0, vol=10.0, pitch=1.0,
                   audio_sample_rate=32000, bitrate=128000, audio_format="mp3", channel=1):
        """
        Create a TTS task
        """
        url = self.API_BASE + self.CREATE_ENDPOINT

        payload = {
            "model": "speech-2.6-hd",
            "text": text,
            "language_boost": "auto",
            "voice_setting": {
                "voice_id": voice_id,
                "speed": float(speed),
                "vol": float(vol),
                "pitch": int(pitch)
            },
            "audio_setting": {
                "audio_sample_rate": int(audio_sample_rate),
                "bitrate": int(bitrate),
                "format": audio_format,
                "channel": int(channel)
            }
        }
        
        print(f"Creating TTS task...")
        print(f"  Text: {text[:50]}{'...' if len(text) > 50 else ''}")
        print(f"  Voice: {voice_id} ({self.VOICES.get(voice_id, 'Unknown')})")
        print(f"  Speed: {speed}x, Volume: {vol}, Pitch: {pitch}")

        response = requests.post(url, headers=self.headers, json=payload)

        if response.status_code != 200:
            raise Exception(f"Failed to create task: {response.status_code} - {response.text}")

        result = response.json()

        if result.get("base_resp", {}).get("status_code") != 0:
            error_msg = result.get("base_resp", {}).get("status_msg", "Unknown error")
            raise Exception(f"API Error: {error_msg}")

        task_id = result.get("task_id") or result.get("data", {}).get("task_id")
        if not task_id:
            raise Exception(f"No task_id in response: {result}")

        print(f"✓ Task created: {task_id}")
        return result

    def check_status(self, task_id):
        """Check task status"""
        url = f"{self.API_BASE}{self.QUERY_ENDPOINT}?task_id={task_id}"

        response = requests.get(url, headers=self.headers)

        if response.status_code != 200:
            raise Exception(f"Failed to check status: {response.status_code} - {response.text}")

        return response.json()

    def wait_for_completion(self, task_id, poll_interval=2, max_wait=300):
        """Poll task status until completion"""
        print(f"Waiting for task completion (polling every {poll_interval}s)...")

        start_time = time.time()
        dots = 0

        while time.time() - start_time < max_wait:
            result = self.check_status(task_id)

            status = result.get("status") or result.get("data", {}).get("status")
            file_id = result.get("file_id") or result.get("data", {}).get("file_id")

            # Print progress indicator
            dots = (dots + 1) % 4
            progress = "." * dots + " " * (3 - dots)
            elapsed = int(time.time() - start_time)
            print(f"\r  Status: {status or 'checking'}{progress} ({elapsed}s)", end="", flush=True)

            # Check if completed
            if status == "Success" and file_id:
                print(f"\n✓ Task completed! File ID: {file_id}")
                return result
            elif status == "Failed":
                error_msg = result.get("error_msg", "Unknown error")
                raise Exception(f"Task failed: {error_msg}")

            time.sleep(poll_interval)

        raise TimeoutError(f"Task did not complete within {max_wait} seconds")

    def download_audio(self, file_id, output_path):
        """Download generated audio file"""
        url = f"{self.API_BASE}{self.DOWNLOAD_ENDPOINT}?file_id={file_id}"

        print(f"Downloading audio file...")

        response = requests.get(url, headers=self.headers)

        if response.status_code != 200:
            raise Exception(f"Failed to download: {response.status_code} - {response.text}")

        # Ensure output directory exists
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Write audio content
        with open(output_path, 'wb') as f:
            f.write(response.content)

        file_size = len(response.content) / 1024  # KB
        print(f"✓ Downloaded: {output_path} ({file_size:.1f} KB)")

        return output_path

    def synthesize(self, text, output_path, **kwargs):
        """Complete workflow"""
        # Step 1: Create task
        result = self.create_task(text, **kwargs)
        task_id = result.get("task_id") or result.get("data", {}).get("task_id")

        # Step 2: Wait for completion
        result = self.wait_for_completion(task_id)
        file_id = result.get("file_id") or result.get("data", {}).get("file_id")

        # Step 3: Download audio
        return self.download_audio(file_id, output_path)


def find_project_root():
    """Find project root"""
    current = Path.cwd()
    markers = ['.git', '.claude', 'package.json', 'pyproject.toml', 'SKILL.md']
    while current != current.parent:
        if any((current / marker).exists() for marker in markers):
            return current
        current = current.parent
    return Path.cwd()


def generate_output_filename(base_name):
    """Generate timestamped filename"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    name = Path(base_name).stem
    ext = Path(base_name).suffix or ".mp3"
    return f"{name}_{timestamp}{ext}"


def main():
    parser = argparse.ArgumentParser(description="MiniMax Text-to-Speech Generator")
    parser.add_argument("text", help="Text to synthesize into speech (Chinese)")
    parser.add_argument("--voice", default="male-qn-qingse", help="Voice ID")
    parser.add_argument("--speed", type=float, default=1.0, help="Speech speed")
    parser.add_argument("--pitch", type=float, default=1.0, help="Voice pitch")
    parser.add_argument("--vol", type=float, default=10.0, help="Volume")
    parser.add_argument("--sample-rate", type=int, default=32000, help="Sample rate")
    parser.add_argument("--bitrate", type=int, default=128000, help="Bitrate")
    parser.add_argument("--format", default="mp3", help="Audio format")
    parser.add_argument("--channel", type=int, default=1, help="Channels")
    parser.add_argument("--output", default="output.mp3", help="Output filename")
    parser.add_argument("--output-dir", default=None, help="Output directory")
    parser.add_argument("--no-timestamp", action="store_true", help="Don't add timestamp")
    parser.add_argument("--api-key", default=None, help="API key")

    args = parser.parse_args()

    # Determine output directory
    if args.output_dir:
        output_dir = Path(args.output_dir)
    else:
        project_root = find_project_root()
        output_dir = project_root / "audio"

    if args.no_timestamp:
        output_filename = args.output
    else:
        output_filename = generate_output_filename(args.output)

    output_path = output_dir / output_filename

    try:
        client = MiniMaxTTS(api_key=args.api_key)
        result_path = client.synthesize(
            text=args.text,
            output_path=output_path,
            voice_id=args.voice,
            speed=args.speed,
            vol=args.vol,
            pitch=args.pitch,
            audio_sample_rate=args.sample_rate,
            bitrate=args.bitrate,
            audio_format=args.format,
            channel=args.channel
        )
        return 0
    except Exception as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
