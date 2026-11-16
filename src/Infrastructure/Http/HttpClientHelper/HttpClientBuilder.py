import asyncio
import json
import logging
from uuid import uuid4
from datetime import datetime
from typing import Dict, Optional, Any
from urllib.parse import quote, urlencode
from Domain.Entities.Internals.MicroserviceCallTraceEntity import MicroserviceCallTraceEntity
from Domain.Containers.MemoryEvents.MicroserviceCallMemoryQueue import MicroserviceCallMemoryQueue
from Infrastructure.HttpClientHelper.Entities.HttpResponseEntity import HttpResponseEntity
from Infrastructure.HttpClientHelper.HttpClientConnector import HttpClientConnector
from Infrastructure.HttpClientHelper.HttpClientLogger import HttpClientLogger

# ********************************************************************************************************
# * Copyright © 2025 Arify Labs - All rights reserved.
# *
# * Info                  : Build a http request Handler.
# *
# * By                    : Victor Jhampier Caxi Maquera
# * Email/Mobile/Phone    : victorjhampier@gmail.com | 968991*14
# *
# * Creation date         : 03/01/2026
# *
# **********************************************************************************************************


class HttpClientBuilder:
    _MAX_TRACE_PAYLOAD_LENGTH = 4096

    def __init__(self, http_connector: HttpClientConnector, logger: logging.Logger) -> None:
        self.__ApiClient: HttpClientConnector = http_connector
        self.__base_url: str = ""
        self.__endpoint: str = ""
        self.__headers: dict = {}
        self.__path_params: dict = {}
        self.__query: dict = {}
        self.__memory_enabled: bool = False
        self.__container: Optional[MicroserviceCallMemoryQueue] = None
        self.__operation_name: str = ""
        self.__keyword: Optional[str] = None
        self.__timeout: Optional[float] = None
        self.__start_datetime: datetime = datetime.now().astimezone()
        self._logger: logging.Logger = HttpClientLogger.set_logger().getChild(self.__class__.__name__)

    def timeout(self, timeout: float) -> "HttpClientBuilder":
        if timeout <= 0:
            raise ValueError("HTTP timeout must be positive.")
        self.__timeout = timeout
        return self

    def http(self, base_url: str) -> "HttpClientBuilder":
        self.__base_url = base_url.rstrip("/")
        return self

    def endpoint(self, endpoint: str) -> "HttpClientBuilder":
        self.__endpoint = endpoint.lstrip("/")
        return self

    def header(self, key: str, value: str) -> "HttpClientBuilder":
        self.__headers[key] = value
        return self

    def authorization(self, key: str, value: str) -> "HttpClientBuilder":
        # Método adicional, no en la interfaz
        self.__headers["Authorization"] = f"{key} {value}"
        return self

    def headers(self, headers: Dict[str, str]) -> "HttpClientBuilder":
        self.__headers.update(headers)
        return self

    def param(self, key: str, value: str) -> "HttpClientBuilder":
        self.__path_params[key] = value
        return self

    def params(self, params: Dict[str, str]) -> "HttpClientBuilder":
        self.__path_params.update(params)
        return self

    def query(self, key: str, value: str) -> "HttpClientBuilder":
        self.__query[key] = value
        return self

    def queries(self, queries: Dict[str, str]) -> "HttpClientBuilder":
        self.__query.update(queries)
        return self

    def _build_final_url(self) -> str:
        path = f"{self.__base_url}/{self.__endpoint}"

        # Path params: solo reemplazan placeholders dentro del path.
        # Se escapan con urllib.parse.quote para evitar caracteres especiales.
        for key, value in self.__path_params.items():
            placeholder = "{" + str(key) + "}"
            if placeholder not in path:
                raise ValueError(f"Path param '{key}' no tiene placeholder en endpoint. Use '{{{key}}}' o envíelo como query param.")
            path = path.replace(placeholder, quote(str(value), safe=""))

        return path

    def _ensure_default_headers(self) -> None:
        if not self.__headers:
            self.__headers["Content-Type"] = "application/json"

    async def get(self) -> HttpResponseEntity:
        return await self._send("GET")

    async def post(self, body: Optional[dict] = None) -> HttpResponseEntity:
        return await self._send("POST", body)

    async def put(self, body: Optional[dict] = None) -> HttpResponseEntity:
        return await self._send("PUT", body)

    async def _send(self, method: str, body: Optional[dict] = None) -> HttpResponseEntity:
        self._ensure_default_headers()
        final_url = ""

        try:
            final_url = self._build_final_url()
            response = await self.__ApiClient.request_async(
                method,
                final_url,
                json=body,
                params=self.__query,
                headers=self.__headers,
                timeout=self.__timeout,
            )
            await self._safe_capture_complete_trace(method, body, response)
            return response
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            result = HttpResponseEntity(StatusCode=0, Content=None, Url=final_url)
            self._log_warning("HTTP request builder failed", "HttpClientBuilder._send", method, result.StatusCode, result.Url, body, str(exc))
            return result

    async def close(self) -> None:
        await self.__ApiClient.close()

    # Memory queue functionality - optimized implementation
    def with_memory_queue(self, queue: MicroserviceCallMemoryQueue, operation_name: str, keyword: Optional[str] = None) -> "HttpClientBuilder":
        self.__memory_enabled = True
        self.__container = queue
        self.__operation_name = operation_name
        self.__keyword = keyword
        return self

    # Resetea el estado de memory queue para reutilizar la instancia. Útil para optimizar recursos cuando se reutiliza el cliente.
    def _reset_memory_state(self) -> "HttpClientBuilder":
        self.__memory_enabled = False
        self.__container = None
        self.__operation_name = ""
        self.__keyword = None
        return self

    def _serialize_payload(self, payload: Any) -> Optional[str]:
        if payload is None:
            return None

        try:
            if isinstance(payload, (dict, list)):
                serialized = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
            else:
                serialized = str(payload)
        except (TypeError, ValueError):
            serialized = str(payload)

        if len(serialized) <= self._MAX_TRACE_PAYLOAD_LENGTH:
            return serialized
        return serialized[: self._MAX_TRACE_PAYLOAD_LENGTH] + "...[truncated]"

    async def _capture_complete_trace(self, method: str, body: Optional[dict], response: HttpResponseEntity) -> None:
        if not self.__memory_enabled or self.__container is None:
            return

        trace_entity = MicroserviceCallTraceEntity(
            Identity=str(uuid4()),
            TraceId=self.__headers.get("message-identification", ""),
            ChannelId=self.__headers.get("channel-identification", ""),
            DeviceId=self.__headers.get("device-identification", ""),
            Keyword=self.__keyword or "",
            Method=method,
            MicroserviceName="BusinessAPI2.0",
            OperationName=self.__operation_name,
            RequestUrl=response.Url,
            RequestPayload=self._serialize_payload(body),
            RequestDatetime=self.__start_datetime,
            ResponseStatusCode=response.StatusCode,
            ResponsePayload=self._serialize_payload(response.Content),
            ResponseDatetime=datetime.now().astimezone(),
        )

        if not await self.__container.try_push(trace_entity):
            self._logger.warning("Memory trace queue is full", extra={"trace_id": trace_entity.TraceId, "payload": {str(trace_entity)}})

    async def _safe_capture_complete_trace(self, method: str, body: Optional[dict], response: HttpResponseEntity) -> None:
        try:
            await self._capture_complete_trace(method, body, response)
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            self._log_warning("HTTP memory trace capture failed", "HttpClientBuilder._capture_complete_trace", method, response.StatusCode, response.Url, body, str(exc))

    async def _capture_error_trace(self, method: str, body: Optional[dict], error_message: str) -> None:
        if not self.__memory_enabled or self.__container is None:
            return

        request_url = self._build_final_url()
        if self.__query:
            request_url = f"{request_url}?{urlencode(self.__query)}"

        trace_entity = MicroserviceCallTraceEntity(
            Identity=str(uuid4()),
            TraceId=self.__headers.get("message-identification", ""),
            ChannelId=self.__headers.get("channel-identification", ""),
            DeviceId=self.__headers.get("device-identification", ""),
            Keyword=self.__keyword or "",
            Method=method,
            MicroserviceName="BusinessAPI2.0",
            OperationName=self.__operation_name,
            RequestUrl=request_url,
            RequestPayload=self._serialize_payload(body),
            RequestDatetime=self.__start_datetime,
            ResponseStatusCode=408,  # Timeout o error de conexión
            ResponsePayload=self._serialize_payload({"error": error_message}),
            ResponseDatetime=datetime.now().astimezone(),
        )

        if not await self.__container.try_push(trace_entity):
            self._logger.warning("Memory trace queue is full", extra={"trace_id": trace_entity.TraceId, "payload": {str(trace_entity)}})

    def _log_warning(self, message: str, operation: str, method: str, status_code: int, url: str, request_body: Any, response_body: Any) -> None:
        self._logger.warning(
            message,
            extra={
                "payload": {
                    "operation": operation,
                    "method": method,
                    "status_code": status_code,
                    "url": url,
                    "request_body": request_body,
                    "response_body": response_body,
                }
            },
        )
