"""Optional per-process OpenTelemetry spans with bounded local export."""
from collections import deque
from contextlib import contextmanager
import uuid


class Tracing:
    def __init__(self, service, enabled):
        self.enabled=enabled
        if not enabled:
            return
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace.export import SimpleSpanProcessor, SpanExporter, SpanExportResult
        from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator
        self.finished=deque(maxlen=64)
        finished=self.finished

        class LocalExporter(SpanExporter):
            def export(self, spans):
                finished.extend(spans)
                return SpanExportResult.SUCCESS

        self.provider=TracerProvider(resource=Resource.create({"service.name":service}))
        self.provider.add_span_processor(SimpleSpanProcessor(LocalExporter()))
        self.tracer=self.provider.get_tracer("causalops.http")
        self.propagator=TraceContextTextMapPropagator()

    @contextmanager
    def server(self, header, name):
        if not self.enabled:
            yield uuid.uuid4().hex[:16], None
            return
        from opentelemetry.trace import SpanKind
        context=self.propagator.extract({"traceparent":header})
        with self.tracer.start_as_current_span(name,context=context,kind=SpanKind.SERVER) as span:
            carrier={}
            self.propagator.inject(carrier)
            yield carrier["traceparent"].split("-")[2], span

    def close(self):
        if self.enabled:
            self.provider.shutdown()
