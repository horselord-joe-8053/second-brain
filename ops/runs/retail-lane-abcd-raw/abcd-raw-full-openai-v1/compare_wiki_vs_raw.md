# Wiki vs raw-sources RAG

- Wiki run: `abcd-full-openai-v2`
- Raw run: `abcd-raw-full-openai-v1`

| Lane | Wiki % | Raw % | Δ (raw−wiki) | Wiki hard % | Raw hard % |
|------|--------|-------|--------------|-------------|------------|
| B | 43.3 | 64.4 | 21.1 | 3.3 | 26.7 |
| C | 37.8 | 66.7 | 28.9 | 0.0 | 23.3 |
| D | 67.8 | 65.6 | -2.2 | 40.0 | 30.0 |

_Lane D: wiki used full-copy `wiki/sources/`; raw uses split-less files under `raw/sources/`._

## Latency (harness `latency_ms`, compared lanes only)

_Rows: wiki **270**, raw **270** · lanes **B, C, D**._

| Stage | Wiki mean | Wiki p50 | Raw mean | Raw p50 | Raw ÷ Wiki (mean) |
|-------|-----------|----------|----------|---------|-------------------|
| Retrieval | 4393.4 ms | 4422.0 ms | 306.5 ms | 262.0 ms | 14.3× |
| Answer LLM | 1280.9 ms | 1133.0 ms | 1126.0 ms | 1031.0 ms | 1.1× |
| Judge LLM | 886.7 ms | 1155.0 ms | 868.6 ms | 1108.0 ms | 1.0× |
| Row total | 6561.0 ms | 6302.0 ms | 2301.1 ms | 2507.0 ms | 2.9× |

- Wiki retrieval share of row time: **67.0%**
- Raw retrieval share of row time: **13.3%**

_Wall clock is sequential benchmark time (see ops log `elapsed_sec`); row latencies sum to less than wall when startup/index/overhead apply._
