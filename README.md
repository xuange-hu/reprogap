# reprogap


[![ci](https://github.com/xuange-hu/reprogap/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/xuange-hu/reprogap/actions/workflows/ci.yml) [![v1](https://img.shields.io/badge/tag-v1-blue)](https://github.com/xuange-hu/reprogap/releases/tag/v1)

**基础镜像写 latest、依赖不钉版本、把构建时间戳烙进产物——可复现构建无从谈起。reprogap 逐行找出这些破坏确定性的因素。** 零依赖 Python 3.10+；text/json 双出口共用同一份 Report；每条结论带可复核证据。

## 三步跑通

```bash
cd reprogap
python -m pip install "reprogap @ git+https://github.com/xuange-hu/reprogap@v1"
python -m reprogap --build config/Dockerfile
python -m reprogap --build config/Dockerfile --format json
python -m reprogap --build config/Dockerfile --fail-on critical
```

第一条命令输出：

```text
reprogap report
  scanned   : 6
  findings  : 5
  [critical] RP001 Dockerfile:1 latest base image
             evidence: FROM python:latest
  [high    ] RP002 Dockerfile:3 unpinned dependency install
             evidence: RUN apt-get install -y curl
  [high    ] RP002 Dockerfile:4 unpinned dependency install
             evidence: RUN npm install left-pad
  [medium  ] RP003 Dockerfile:5 build timestamp baked in
             evidence: RUN echo $(date +%s) > BUILD_TIME
  [medium  ] RP004 Dockerfile:6 non-deterministic file order
             evidence: RUN ls files/ > manifest.txt
```

## 规则表

| ID | 严重度 | 判据 |
|---|---|---|
| RP001 | critical | FROM uses the latest tag, so builds are not reproducible |
| RP002 | high | a package install command has no version constraint |
| RP003 | medium | build time or a clock value is written into the artifact |
| RP004 | medium | ls output is used without an explicit sort |

## 设计要点

- A versioned install is not flagged: the detector requires an explicit version token to stay quiet.
- Only clock values that are written somewhere are findings; a bare date in a comment is ignored.
- Every finding keeps its line number so a build maintainer can fix the exact instruction.

## 输出契约

- 零命中必须写 note，明确「未命中 ≠ 安全」。
- 解析失败写 errors，不静默跳过。
- text/json 只消费同一个 Report，格式化阶段禁止二次筛选。
- `--fail-on` 控制 findings 退出码；`none` 对 findings 恒为 0；解析或 I/O 错误固定退出 2。

## 热点交叉

2026 热点：供应链投毒需要可复现构建才有证据基础；SLSA provenance 的可信度依赖确定性构建。前六批 58 项目无构建确定性审计工具。

## 许可

MIT — xuange-hu
