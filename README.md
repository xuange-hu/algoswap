# algoswap


[![ci](https://github.com/xuange-hu/algoswap/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/xuange-hu/algoswap/actions/workflows/ci.yml) [![v1](https://img.shields.io/badge/tag-v1-blue)](https://github.com/xuange-hu/algoswap/releases/tag/v1)

**CSA 说得很直白:不要暂停后量子迁移,要练出「几个月内换掉算法」的能力。algoswap 找出写死在业务逻辑里的算法名和魔法密钥长度,量化迁移成本。** 零依赖 Python 3.10+；text/json 双出口共用同一份 Report；每条结论带可复核证据。

## 三步跑通

```bash
cd algoswap
python -m pip install "algoswap @ git+https://github.com/xuange-hu/algoswap@v1"
python -m algoswap --source config/algoswap.src
python -m algoswap --source config/algoswap.src --format json
python -m algoswap --source config/algoswap.src --fail-on high
```

第一条命令输出：

```text
algoswap report
  scanned   : 8
  findings  : 5
  [high    ] AS001 algoswap.src:6 algorithm literal in business logic
             evidence: alg = "RSA-2048"                      # hardcoded
  [high    ] AS002 algoswap.src:6 magic key size
             evidence: alg = "RSA-2048"                      # hardcoded
  [high    ] AS002 algoswap.src:8 magic key size
             evidence: return rsa_sign(data, key, bits=2048)
  [medium  ] AS003 algoswap.src:1 no crypto abstraction
             evidence: no CryptoProvider/crypto_config/key_provider/import crypto token
  [medium  ] AS004 algoswap.src:7 hardcoded key or certificate path
             evidence: key = load_key("/etc/app/signing.key")
```

## 规则表

| ID | 严重度 | 判据 |
|---|---|---|
| AS001 | high | algorithm name is hardcoded outside a config block |
| AS002 | high | a raw key size literal appears in business code |
| AS003 | medium | source has no provider, config or abstraction indirection |
| AS004 | medium | a key/certificate path is embedded in source |

## 设计要点

- A config block is an explicit lexical region; literals inside it are policy, not hardcoding.
- Abstraction detection is presence-based: a provider/indirection token anywhere means a swap point exists.
- Key paths are reported at the exact line so a migration ticket can be filed against a location.

## 输出契约

- 零命中必须写 note，明确「未命中 ≠ 安全」。
- 解析失败写 errors，不静默跳过。
- text/json 只消费同一个 Report，格式化阶段禁止二次筛选。
- `--fail-on` 控制 findings 退出码；`none` 对 findings 恒为 0；解析或 I/O 错误固定退出 2。

## 热点交叉

2026 热点：CSA 12-02「Build the ability to swap algorithms in months」；AI 密码分析让 lattice 信心边际收窄,算法必须可替换。constant-time-audit 看侧信道,algoswap 看可替换性。

## 许可

MIT — xuange-hu
