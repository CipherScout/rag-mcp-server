# Goals and Background Context

## Goals

- Deliver a standards-compliant MCP server that enables AI applications to build and query documentation knowledge bases with semantic search capabilities
- Provide a self-hosted, privacy-focused solution that eliminates dependency on external vector database services and associated API costs
- Enable developers to index multiple documentation websites (e.g., Python 3.10, 3.11, 3.12) with version-aware querying and independent lifecycle management
- Implement production-ready crawling with Crawl4AI, semantic chunking (512 tokens, 15% overlap), and embeddings using local Ollama with embeddinggemma:300m
- Support real-time job progress visibility via Server-Sent Events (SSE) for transparent crawling, chunking, and indexing operations
- Achieve sub-500ms p95 latency for semantic search queries on libraries with <10K documents
- Enable zero-friction deployment via Docker Compose with single-command setup completing in under 10 minutes
- Maintain 95%+ job completion rate for crawling and indexing operations with intelligent error handling

## Background Context

AI developers building applications with LLMs face critical challenges accessing up-to-date, domain-specific documentation. Current solutions rely on expensive cloud-based vector databases ($100-500/month), introduce data privacy concerns, and lack standardized integration protocols. With the Model Context Protocol (MCP) gaining rapid adoption following Anthropic's November 2024 launch and OpenAI's March 2025 adoption, there's a critical opportunity to establish standardized tooling for documentation access.

The RAG MCP Server addresses this by providing a self-hosted solution that transforms any documentation website into a queryable knowledge base. Built on proven technologies—Crawl4AI (50k+ GitHub stars) for LLM-optimized web scraping, PostgreSQL with pgvector (28x lower p95 latency than Pinecone in 2025 benchmarks), and EmbeddingGemma (highest-ranked open multilingual model under 500M parameters on MTEB)—the system implements research-backed chunking strategies from Databricks' 2025 RAG guide. The solution targets individual developers and small teams (1-10 people) building AI-powered applications who require privacy control, cost efficiency, and version-specific documentation access without the complexity of building RAG infrastructure from scratch.

## Change Log

| Date | Version | Description | Author |
|------|---------|-------------|---------|
| 2025-10-16 | 1.0 | Initial PRD created from approved project brief v2.0 | PM (John) |

---
