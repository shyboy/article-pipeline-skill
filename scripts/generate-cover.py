#!/usr/bin/env python3
"""
封面图生成脚本 — 硅基流动 API
模型: baidu/ERNIE-Image-Turbo
用法: python generate-cover.py --prompt "描述文字" --output /path/to/output.png [--size 1024x1024] [--seed 42]
"""

import argparse
import json
import os
import sys
import urllib.request
import urllib.error
from pathlib import Path


API_URL = "https://api.siliconflow.cn/v1/images/generations"
DEFAULT_MODEL = "baidu/ERNIE-Image-Turbo"
DEFAULT_SIZE = "1024x1024"


def generate_image(prompt: str, api_key: str, model: str = DEFAULT_MODEL,
                   size: str = DEFAULT_SIZE, seed: int | None = None) -> str:
    """调用硅基流动图片生成 API，返回图片 URL。"""
    payload = {
        "model": model,
        "prompt": prompt,
        "image_size": size,
    }
    if seed is not None:
        payload["seed"] = str(seed)

    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        API_URL,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            result = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")
        print(f"API error {e.code}: {detail}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"Network error: {e.reason}", file=sys.stderr)
        sys.exit(1)

    # 响应格式: {"data": [{"url": "..."}], ...}
    images = result.get("data") or result.get("images") or []
    if not images:
        print(f"Unexpected response: {json.dumps(result, ensure_ascii=False)}", file=sys.stderr)
        sys.exit(1)

    return images[0].get("url", "")


def download_image(url: str, output_path: str) -> str:
    """下载图片到本地文件。"""
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    req = urllib.request.Request(url, headers={"User-Agent": "HermesBot/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = resp.read()

    output.write_bytes(data)
    return str(output.resolve())


def main():
    parser = argparse.ArgumentParser(description="封面图生成 — 硅基流动 ERNIE-Image-Turbo")
    parser.add_argument("--prompt", required=True, help="图片描述提示词")
    parser.add_argument("--output", required=True, help="输出文件路径 (png/jpg)")
    parser.add_argument("--size", default=DEFAULT_SIZE, help="图片尺寸 (默认 1024x1024)")
    parser.add_argument("--seed", type=int, default=None, help="随机种子（可选，用于复现）")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"模型名 (默认 {DEFAULT_MODEL})")
    parser.add_argument("--api-key", default=None, help="API Key（默认读 SILICONFLOW_API_KEY 环境变量）")
    args = parser.parse_args()

    api_key = args.api_key or os.environ.get("SILICONFLOW_API_KEY")
    if not api_key:
        print("Error: 需要提供 API Key (--api-key 参数或 SILICONFLOW_API_KEY 环境变量)", file=sys.stderr)
        sys.exit(1)

    # 1. 生成图片
    print(f"正在生成图片: {args.prompt[:60]}...", file=sys.stderr)
    image_url = generate_image(args.prompt, api_key, args.model, args.size, args.seed)
    if not image_url:
        print("Error: API 未返回图片 URL", file=sys.stderr)
        sys.exit(1)

    # 2. 下载图片
    print(f"正在下载图片到 {args.output}...", file=sys.stderr)
    saved_path = download_image(image_url, args.output)
    print(saved_path)


if __name__ == "__main__":
    main()
