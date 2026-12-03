# Distributed Rate Limiter & API Gateway Middleware

[![CI Pipeline](https://github.com/jaydenrrr22/Distributed-Rate-Limiter-API-Gateway-Middleware/actions/workflows/ci.yml/badge.svg)](https://github.com/jaydenrrr22/Distributed-Rate-Limiter-API-Gateway-Middleware/actions/workflows/ci.yml)
![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)
![Redis 7](https://img.shields.io/badge/Redis-7_Lua_Scripting-DC382D?logo=redis&logoColor=white)
![Locust](https://img.shields.io/badge/Locust-1%2C462_RPS-2E7D32)

A high-throughput, horizontally scalable API gateway middleware built with **FastAPI** and **Redis 7**. It enforces strict **Sliding Window Log** rate limits using atomic server-side **Lua scripts**, preventing race-condition quota leakage across distributed application workers while maintaining **1 ms median overhead**.

---

## System Architecture

```mermaid
flowchart LR
    Client([Client / Load Generator]) -->|HTTP Request + X-API-Key / IP| Gateway[FastAPI Gateway Middleware]

    subgraph Redis["Redis 7 (Single-Threaded Atomic Execution)"]
        Lua["EVALSHA sliding_window.lua"]
        ZSet[("Sorted Set (ZSET)<br/>rate_limit:{tier}:{id}")]
        Lua -->|"1. ZREMRANGEBYSCORE (Evict expired)<br/>2. ZCARD (Count active window)<br/>3. ZADD + PEXPIRE (Admit & set TTL)"| ZSet
    end

    Gateway -->|"Preloaded SHA1"| Lua
    Lua -->|"Allowed (remaining, reset)"| Gateway
    Lua -->|"Rejected (retry_after_ms)"| Gateway

    Gateway -->|"200 OK + X-RateLimit-* Headers"| Upstream([Upstream Route /api/data])
    Gateway -->|"429 Too Many Requests + Retry-After"| Client
```
