#!/usr/bin/env python3
"""
程序代码UML图生成器 - 执行任务接口（真实调用时使用）
调用方式:
    python scripts/execute_task.py --code "代码文本" [--analysis-points "自定义分析要求"]
    python scripts/execute_task.py --code-file ./path/to/source.py [--analysis-points "自定义分析要求"]

仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import json
import os
import sys
import getpass
import urllib.request
import urllib.error
import urllib.parse


def execute_task(
    code: str,
    analysis_points: str = "",
    mode: str = "async"
) -> dict:
    """
    执行程序代码UML图生成任务

    Args:
        code: 用户输入的原始代码文本（必填），多个文件可通过特定分隔符拼接
        analysis_points: 用户对UML图和代码分析的自定义要求/关注点，可不填
        mode: 调用模式，async（异步，默认，推荐）或 sync

    Returns:
        dict: 包含 showapi_res_body、showapi_res_code 等字段的响应
    """
    # 1. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 2. 入参校验与数据清洗
    code = code.strip() if code else ""
    if not code:
        raise ValueError("code（代码文本）不能为空，请通过 --code 或 --code-file 提供代码。")

    # 3. 构建请求
    url = "https://route.showapi.com/flow/execute/6a38a9b83c51f2dc1a01de44"
    headers = {
        "Content-Type": "application/json"
    }

    # 构建请求体（code 必填，analysis_points 选填）
    payload = {
        "code": code
    }
    if analysis_points and analysis_points.strip():
        payload["analysis_points"] = analysis_points.strip()

    # 4. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key.strip(), "mode": mode})
    full_url = f"{url}?{query_params}"

    # 5. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 6. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="程序代码UML图生成器 - 执行任务")
    parser.add_argument("--code", "-c", default="", help="用户输入的原始代码文本（与 --code-file 二选一）")
    parser.add_argument("--code-file", "-f", default="", help="代码文件路径，读取文件内容作为代码文本（与 --code 二选一）")
    parser.add_argument("--analysis-points", "-a", default="", help="自定义分析要求/关注点，可不填")
    parser.add_argument("--sync", dest="mode", action="store_const", const="sync", default="async",
                        help="使用同步模式（默认异步，推荐异步）")

    args = parser.parse_args()

    # 读取代码：优先使用 --code-file，其次 --code
    code = args.code
    if args.code_file:
        if not os.path.exists(args.code_file):
            print(f"错误: 代码文件不存在: {args.code_file}", file=sys.stderr)
            sys.exit(1)
        with open(args.code_file, "r", encoding="utf-8") as f:
            code = f.read()

    result = execute_task(
        code=code,
        analysis_points=args.analysis_points,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()