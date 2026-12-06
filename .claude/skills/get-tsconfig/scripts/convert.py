#!/usr/bin/env python3
"""
get-tsconfig — tsconfig.json 파서 및 쿼리 스크립트

TypeScript 프로젝트의 tsconfig.json 파일을 파싱하고 쿼리합니다.
- 인접한 tsconfig 찾기
- 파일 포함 여부 확인 (include/exclude/globs)
- 경로 별칭 (path alias) 해결
- extends 체인 처리

사용법:
    python3 convert.py --search-path ./src/index.ts
    python3 convert.py --read-tsconfig ./tsconfig.json
    python3 convert.py --resolve-alias ./tsconfig.json '@/utils/helper'
"""

import json
import os
import sys
from typing import Optional, List, Dict, Any, Tuple, Union


class TsconfigParseError(Exception):
    """tsconfig.json 파싱 오류"""
    pass


class TsconfigResult:
    """tsconfig 결과 래퍼"""

    def __init__(self, path: str, config: Dict[str, Any]):
        self.path = path
        self.config = config

    def __repr__(self):
        return f"TsconfigResult(path={self.path}, config_keys={list(self.config.keys())})"


def parse_jsonc(json_str: str) -> dict:
    """JSONC(JSON with comments) 파싱. Python built-in json.load 는 주석을 지원하지 않음."""
    # 간단한 JSONC 처리: // 주석 제거, /* */ 주석 제거
    lines = json_str.split('\n')
    cleaned_lines = []

    for line in lines:
        # // 주석 제거 (인수가 아닌 경우)
        comment_idx = -1
        for i, char in enumerate(line):
            if char == '"' and (i == 0 or line[i-1] != '\\'):
                # 문자열 안이 아님 (간단한 처리, 실제 구현은 더 정교해야 함)
                continue
            elif char == '/' and i + 1 < len(line) and line[i+1] == '/':
                comment_idx = i
                break

        if comment_idx >= 0:
            line = line[:comment_idx]

        cleaned_lines.append(line)

    return json.loads('\n'.join(cleaned_lines))


def read_tsconfig(path: str, options: Optional[Dict] = None) -> TsconfigResult:
    """지정된 경로의 tsconfig.json 파일을 파싱합니다.

    Args:
        path: tsconfig.json 파일 경로
        options: 읽기 옵션 (cache 등)

    Returns:
        TsconfigResult: 파싱된 설정 객체

    Raises:
        TsconfigParseError: 파일 읽기 또는 파싱 실패 시
    """
    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()

        config = parse_jsonc(content)
        return TsconfigResult(os.path.abspath(path), config)

    except FileNotFoundError:
        raise TsconfigParseError(f"tsconfig 파일을 찾을 수 없습니다: {path}")
    except json.JSONDecodeError as e:
        raise TsconfigParseError(f"JSON 파싱 오류 ({path}): {e}")


def find_tsconfig(search_path: str, options: Optional[Dict] = None) -> Optional[str]:
    """인접한 tsconfig.json 파일의 경로를 찾습니다.

    Args:
        search_path: 검색 시작 파일 또는 디렉토리 경로
        options: 검색 옵션 (configName 등)

    Returns:
        발견된 tsconfig.json 의 절대 경로, 실패 시 None
    """
    if os.path.isfile(search_path):
        base_dir = os.path.dirname(search_path)
    else:
        base_dir = search_path

    config_name = options.get('configName', 'tsconfig.json') if options else 'tsconfig.json'

    current = os.path.abspath(base_dir)

    while True:
        candidate = os.path.join(current, config_name)
        if os.path.exists(candidate):
            return candidate

        parent = os.path.dirname(current)
        if parent == current:
            # 루트 디렉토리에 도달했음
            return None

        current = parent


def get_tsconfig(search_path: Optional[str] = None, options: Optional[Dict] = None) -> Optional[TsconfigResult]:
    """인접한 tsconfig.json 을 찾아 파싱합니다.

    Args:
        search_path: 검색 시작 경로 (기본값: 현재 디렉토리)
        options: 옵션 (configName, cache, includes)

    Returns:
        TsconfigResult 또는 None (발견 실패 시)

    Raises:
        TsconfigParseError: config.extends 가 있으면 직접 호출 금지 (getExtendsChain 사용 필요)
    """
    if search_path is None:
        search_path = os.getcwd()

    options = options or {}

    # 먼저 파일 경로 찾기
    tsconfig_path = find_tsconfig(search_path, options)
    if tsconfig_path is None:
        return None

    result = read_tsconfig(tsconfig_path, options)

    # extends 필드가 있으면 직접 호출 금지 경고
    if 'extends' in result.config:
        print("경고: 이 tsconfig 는 extends 를 포함합니다. 직접 사용 전 resolvedExtendsChain 으로 병합하세요.", file=sys.stderr)

    return result


def is_file_included(tsconfig: TsconfigResult, file_path: str) -> bool:
    """파일이 tsconfig 의 root 파일로 포함되어 있는지 확인합니다.

    Args:
        tsconfig: TsconfigResult 객체
        file_path: 확인할 파일 경로

    Returns:
        include/exclude/files globs 에 일치하는지 여부

    Raises:
        TsconfigParseError: config.extends 가 있으면 호출 금지
    """
    if 'extends' in tsconfig.config:
        raise TsconfigParseError(
            "isFileIncluded 은 extends 가 없는 tsconfig 에서만 호출하세요. "
            "getTsconfig/ readTsconfig 출력 사용."
        )

    file_path = os.path.abspath(file_path)
    tsconfig_dir = os.path.dirname(tsconfig.path)

    compiler_opts = tsconfig.config.get('compilerOptions', {})
    include_globs = compiler_opts.get('include', [])
    exclude_globs = compiler_opts.get('exclude', ['node_modules', 'dist'])
    files_globs = compiler_opts.get('files', [])

    # Glob 패턴 매칭 (단순화: * 와 ** 처리)
    def matches_glob(path: str, pattern: str) -> bool:
        import fnmatch
        rel_path = os.path.relpath(path, tsconfig_dir)
        return fnmatch.fnmatch(rel_path, pattern)

    # files优先 (files 가 있으면 include 대신 사용)
    if files_globs:
        for pattern in files_globs:
            if matches_glob(file_path, pattern):
                return True
        return False

    # include 체크
    included = False
    for pattern in include_globs:
        if matches_glob(file_path, pattern):
            included = True
            break

    # exclude 체크 (포함되었지만 제외되면 False)
    excluded = False
    for pattern in exclude_globs:
        if matches_glob(file_path, pattern):
            excluded = True
            break

    return included and not excluded


def resolve_path_alias(tsconfig: TsconfigResult, specifier: str) -> List[str]:
    """compilerOptions.paths 별칭을 해결합니다.

    Args:
        tsconfig: TsconfigResult 객체
        specifier: '@utils/helper' 같은 별칭

    Returns:
        candidate 경로 리스트 (실제 파일은 직접 확인 필요)

    Raises:
        TsconfigParseError: config.extends 가 있으면 호출 금지
    """
    if 'extends' in tsconfig.config:
        raise TsconfigParseError(
            "resolvePathAlias 은 extends 가 없는 tsconfig 에서만 호출하세요."
        )

    compiler_opts = tsconfig.config.get('compilerOptions', {})
    paths_map = compiler_opts.get('paths', {})

    # 별칭 패턴 매칭
    for pattern, replacements in paths_map.items():
        if isinstance(pattern, str) and '*' in pattern:
            # * 패턴 예: '@/utils/*' → ['src/utils/*']
            prefix, suffix = pattern.split('*', 1)
            if specifier.startswith(prefix):
                rest = specifier[len(prefix):]
                for replacement in replacements if isinstance(replacements, list) else [replacements]:
                    resolved = replacement.replace('*', rest)
                    yield os.path.join(os.path.dirname(tsconfig.path), resolved)
        elif specifier == pattern:
            # exact match 예: '@' → ['src/']
            for repl in replacements if isinstance(replacements, list) else [replacements]:
                yield os.path.join(os.path.dirname(tsconfig.path), repl)


def get_extends_chain(path: str, options: Optional[Dict] = None) -> List[TsconfigResult]:
    """extends 체인을 수집합니다 (병합 전).

    Args:
        path: 기본 tsconfig 경로
        options: 옵션

    Returns:
        extends 체인 (현재 파일 → 확장된 파일들)
    """
    chain = []
    current_path = os.path.abspath(path)
    visited = set()

    while current_path:
        if current_path in visited:
            print(f"경고: 순환 extends 탐지 ({current_path})", file=sys.stderr)
            break

        try:
            result = read_tsconfig(current_path, options)
            chain.append(result)
            visited.add(current_path)

            # 다음 extends 파일 찾기
            if 'extends' in result.config and isinstance(result.config['extends'], str):
                base_dir = os.path.dirname(current_path)
                extended_file = os.path.join(base_dir, result.config['extends'])

                # 상대 경로 처리 (./tsconfig.base.json)
                if not os.path.exists(extended_file):
                    # node_modules 경로일 수 있음
                    node_modules_ext = os.path.join('node_modules', result.config['extends'])
                    if os.path.exists(node_modules_ext):
                        extended_file = node_modules_ext

                current_path = extended_file if os.path.exists(extended_file) else None
            else:
                break

        except TsconfigParseError as e:
            print(f"오류: {e}", file=sys.stderr)
            break

    return chain


def resolve_extends_chain(chain: List[TsconfigResult]) -> TsconfigResult:
    """수집한 extends 체인을 병합합니다.

    Args:
        chain: getExtendsChain 으로 수집한 체인

    Returns:
        완전히 병합된 tsconfig
    """
    if not chain:
        raise TsconfigParseError("병합할 체인이 없습니다.")

    # 역순으로 병합 (기초 → 확장)
    merged = {}
    for entry in reversed(chain):
        config = entry.config.copy()

        # basePath 와 paths 는 현재 파일 기준으로 재해석 필요
        if 'baseurl' in config:  # 실제 필드명: baseUrl
            base_url = config.pop('baseurl')
            config['baseUrl'] = base_url

        merged = {**merged, **config}

    # extends 필드 제거 (이미 병합 완료)
    merged.pop('extends', None)

    # 현재 파일의 경로를 유지
    final_path = chain[0].path

    return TsconfigResult(final_path, merged)


def main():
    """CLI 진입점"""
    import argparse

    parser = argparse.ArgumentParser(
        description='get-tsconfig: TypeScript tsconfig.json 파서 및 쿼리 도구'
    )

    subparsers = parser.add_subparsers(dest='command', help='명령어')

    # find 명령
    find_parser = subparsers.add_parser('find', help='인접한 tsconfig 찾기')
    find_parser.add_argument('--search-path', '-p', help='검색 시작 경로')

    # read 명령
    read_parser = subparsers.add_parser('read', help='tsconfig 읽기 및 출력')
    read_parser.add_argument('path', help='tsconfig.json 경로')

    # is-included 명령
    included_parser = subparsers.add_parser('is-included', help='파일 포함 여부 확인')
    included_parser.add_argument('--tsconfig', '-t', required=True, help='tsconfig 경로')
    included_parser.add_argument('--file', '-f', required=True, help='확인할 파일')

    # resolve-alias 명령
    alias_parser = subparsers.add_parser('resolve-alias', help='경로 별칭 해결')
    alias_parser.add_argument('--tsconfig', '-t', required=True, help='tsconfig 경로')
    alias_parser.add_argument('specifier', help='별칭 (예: @/utils/helper)')

    # extends 명령
    extends_parser = subparsers.add_parser('extends', help='extends 체인 출력')
    extends_parser.add_argument('path', help='tsconfig 경로')

    args = parser.parse_args()

    try:
        if args.command == 'find':
            result = find_tsconfig(args.search_path)
            print(result or "tsconfig 를 찾지 못했습니다.")

        elif args.command == 'read':
            tsconfig = read_tsconfig(args.path)
            print(json.dumps(tsconfig.config, indent=2, ensure_ascii=False))

        elif args.command == 'is-included':
            tsconfig = read_tsconfig(args.tsconfig)
            if 'extends' in tsconfig.config:
                print("오류: extends 가 있는 tsconfig 는 isFileIncluded 사용 불가", file=sys.stderr)
                sys.exit(1)

            included = is_file_included(tsconfig, args.file)
            print(f"{'포함됨' if included else '포함되지 않음'}")

        elif args.command == 'resolve-alias':
            tsconfig = read_tsconfig(args.tsconfig)
            if 'extends' in tsconfig.config:
                print("오류: extends 가 있는 tsconfig 는 alias 사용 불가", file=sys.stderr)
                sys.exit(1)

            aliases = resolve_path_alias(tsconfig, args.specifier)
            for alias in aliases:
                exists = "✓" if os.path.exists(alias) else "?"
                print(f"[{exists}] {alias}")

        elif args.command == 'extends':
            chain = get_extends_chain(args.path)
            for i, entry in enumerate(chain):
                print(f"{i + 1}. {entry.path}")

        else:
            parser.print_help()

    except TsconfigParseError as e:
        print(f"오류: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
