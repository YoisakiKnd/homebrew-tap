#!/usr/bin/env python3
"""Sync Teleaf (`teleaf` formula & cask) and Teleaf TUI (`teleaf-tui` formula) after checking all release assets."""
import hashlib
import json
import os
import re
import urllib.request
from pathlib import Path

REPOSITORY = 'YoisakiKnd/teleaf'
BASE = f'https://github.com/{REPOSITORY}'
LATEST = f'https://api.github.com/repos/{REPOSITORY}/releases/latest'
ROOT = Path(__file__).resolve().parents[1]
TARGET_FORMULA = ROOT / 'Formula/teleaf.rb'
TARGET_TUI_FORMULA = ROOT / 'Formula/teleaf-tui.rb'
TARGET_CASK = ROOT / 'Casks/teleaf.rb'

REQUIRED_ASSETS = ('teleaf.rb', 'teleaf-tui.rb', 'teleaf-cask.rb', 'SHA256SUMS')


def fetch(url):
    headers = {'User-Agent': 'teleaf-homebrew-tap'}
    # Do not forward credentials to release-asset downloads or their redirects.
    if url == LATEST and os.environ.get('GH_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as response:
        return response.read()


def release_assets(release):
    tag = release['tag_name']
    if release['draft'] or release['prerelease'] or not re.fullmatch(r'v\d+\.\d+\.\d+', tag):
        raise ValueError('Expected a stable Teleaf release')
    assets = {asset['name']: asset for asset in release['assets']}
    if len(assets) != len(release['assets']):
        raise ValueError('Duplicate release asset names')
    for name in REQUIRED_ASSETS:
        if assets[name]['browser_download_url'] != f'{BASE}/releases/download/{tag}/{name}':
            raise ValueError(f'Unexpected {name} download URL')
    return tag, assets


def check_asset(asset, content):
    digest = asset.get('digest')
    if digest and digest != 'sha256:' + hashlib.sha256(content).hexdigest():
        raise ValueError(f'GitHub digest mismatch for {asset["name"]}')


def parse_sums(checksums):
    sums = {}
    for line in checksums.decode('utf-8').splitlines():
        match = re.fullmatch(r'([a-f0-9]{64})\s+(\S+)', line)
        if not match or match[2] in sums:
            raise ValueError('Invalid or duplicate SHA256SUMS entry')
        sums[match[2]] = match[1]
    return sums


def validate_formula(tag, assets, sums, formula_bytes, asset_name, class_name, archive_prefix):
    text = formula_bytes.decode('utf-8')
    required = (
        rf'^class {class_name} < Formula$',
        r'^  homepage "' + re.escape(BASE) + r'"$',
        r'^  license "MIT"$',
        r'^  version "' + re.escape(tag[1:]) + r'"$',
    )
    if any(len(re.findall(pattern, text, re.MULTILINE)) != 1 for pattern in required):
        raise ValueError(f'{asset_name}: class, homepage, MIT license or version is incorrect')
    blocks = re.findall(r'^  on_(macos|linux) do\n(.*?)^  end$', text, re.MULTILINE | re.DOTALL)
    if len(blocks) != 2 or {system for system, _ in blocks} != {'macos', 'linux'}:
        raise ValueError(f'{asset_name}: expected macOS and Linux formula blocks')
    if len(re.findall(r'^\s+url ', text, re.MULTILINE)) != 4:
        raise ValueError(f'{asset_name}: expected exactly four archive URLs')
    for system, block in blocks:
        architectures = re.findall(
            r'^    on_(arm|intel) do\n      url "([^"]+)"\n      sha256 "([a-f0-9]{64})"\n    end$',
            block,
            re.MULTILINE,
        )
        if len(architectures) != 2 or {cpu for cpu, _, _ in architectures} != {'arm', 'intel'}:
            raise ValueError(f'{asset_name}: missing or duplicate {system} architecture')
        for cpu, url, digest in architectures:
            arch = 'aarch64' if cpu == 'arm' else 'x86_64'
            filename = f'{archive_prefix}-{tag[1:]}-{system}-{arch}.tar.gz'
            asset = assets[filename]
            expected_url = f'{BASE}/releases/download/{tag}/{filename}'
            if url != expected_url or asset['browser_download_url'] != expected_url:
                raise ValueError(f'{asset_name}: unexpected archive URL for {system}-{arch}')
            if digest != sums.get(filename):
                raise ValueError(f'{asset_name}: checksum differs from SHA256SUMS: {filename}')
            if asset.get('digest') != 'sha256:' + digest:
                raise ValueError(f'{asset_name}: missing or inconsistent GitHub archive digest: {filename}')
    check_asset(assets[asset_name], formula_bytes)


def validate_cask(tag, assets, sums, cask_bytes):
    text = cask_bytes.decode('utf-8')
    version = tag[1:]
    required = (
        r'^# License: MIT\b',
        r'^cask "teleaf" do$',
        r'^  version "' + re.escape(version) + r'"$',
        r'^  homepage "' + re.escape(BASE) + r'"$',
        r'^  url "' + re.escape(BASE) + r'/releases/download/v#\{version\}/teleaf-#\{version\}-macos-#\{arch\}\.tar\.gz"$',
        r'^  app "Teleaf\.app"$',
    )
    if any(len(re.findall(pattern, text, re.MULTILINE)) != 1 for pattern in required):
        raise ValueError('teleaf-cask.rb: cask header, MIT license comment, version, URL or app stanza is incorrect')
    sha_match = re.search(
        r'^  sha256 arm:\s+"([a-f0-9]{64})",\n\s+intel:\s+"([a-f0-9]{64})"$',
        text,
        re.MULTILINE,
    )
    if not sha_match:
        raise ValueError('teleaf-cask.rb: missing arm/intel sha256 pair')
    for arch, digest in (('aarch64', sha_match[1]), ('x86_64', sha_match[2])):
        filename = f'teleaf-{version}-macos-{arch}.tar.gz'
        asset = assets[filename]
        if digest != sums.get(filename):
            raise ValueError(f'teleaf-cask.rb: checksum differs from SHA256SUMS: {filename}')
        if asset.get('digest') != 'sha256:' + digest:
            raise ValueError(f'teleaf-cask.rb: missing or inconsistent GitHub archive digest: {filename}')
    check_asset(assets['teleaf-cask.rb'], cask_bytes)


def validate(release, formula, tui_formula, cask, checksums):
    tag, assets = release_assets(release)
    sums = parse_sums(checksums)
    validate_formula(tag, assets, sums, formula, 'teleaf.rb', 'Teleaf', 'teleaf')
    validate_formula(tag, assets, sums, tui_formula, 'teleaf-tui.rb', 'TeleafTui', 'teleaf-tui')
    validate_cask(tag, assets, sums, cask)
    check_asset(assets['SHA256SUMS'], checksums)


def atomic_write(target, content):
    target = Path(target)
    if target.exists() and target.read_bytes() == content:
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix('.rb.tmp')
    try:
        temporary.write_bytes(content)
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)
    return True


def sync(fetcher=fetch, targets=None):
    if targets is None:
        targets = (TARGET_FORMULA, TARGET_TUI_FORMULA, TARGET_CASK)
    elif isinstance(targets, Path):
        targets = (targets, targets.with_name('teleaf-tui.rb'), targets.parent.parent / 'Casks/teleaf.rb')
    formula_target, tui_target, cask_target = targets

    release = json.loads(fetcher(LATEST))
    tag, assets = release_assets(release)
    formula = fetcher(assets['teleaf.rb']['browser_download_url'])
    tui_formula = fetcher(assets['teleaf-tui.rb']['browser_download_url'])
    cask = fetcher(assets['teleaf-cask.rb']['browser_download_url'])
    checksums = fetcher(assets['SHA256SUMS']['browser_download_url'])
    validate(release, formula, tui_formula, cask, checksums)

    changed = any([
        atomic_write(formula_target, formula),
        atomic_write(tui_target, tui_formula),
        atomic_write(cask_target, cask),
    ])
    if not changed:
        print(f'Teleaf & Teleaf TUI {tag[1:]} are already current')
        return False
    print(f'Updated Teleaf & Teleaf TUI to {tag[1:]} (all desktop & TUI URLs and SHA-256 digests verified)')
    return True


if __name__ == '__main__':
    sync()
