This Proof of Concept (PoC) demonstrates a robust, production-ready approach to integrating native rate limiting into the Django core. The implementation prioritizes three architectural pillars:

- **Atomic Distributed Counting**: By utilizing the cache.incr() and cache.aincr() methods, the middleware ensures strict atomicity. This eliminates race conditions that typically occur in multi-process environments (e.g., Gunicorn/Uvicorn) when using a standard "get-then-set" logic.

- **Dual-Nature Compatibility**: Leveraging the @sync_and_async_middleware decorator, the implementation provides native support for both WSGI and ASGI workflows. This design prevents unnecessary thread-switching overhead, ensuring that asynchronous requests remain non-blocking throughout the cache-interaction lifecycle.

- **Extensible Strategy Pattern**: The identification logic is decoupled from the middleware flow. While this PoC uses a hybrid IP/User-ID identifier, the architecture is designed to be easily extended to support JWT claims, API keys, or custom headers, aligning with the "pluggable" philosophy of Django.