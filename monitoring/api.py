from ninja import Router
from ninja.params import Header, Query
from typing import List, Optional, Any
from django.shortcuts import get_object_or_404
from . import models
from .schemas import ServerCreate, ServerOut, MetricCreate, MetricOut, AlertOut
from tasks.api import get_current_user
from django.db.models import Avg
import logging

router = Router()

# Simple thresholds (could be made configurable per-server)
THRESHOLDS = {
    'cpu': 90.0,
    'memory': 90.0,
    'load': 5.0,
}

logger = logging.getLogger(__name__)


@router.post('/servers/', response=ServerOut)
def create_server(request: Any, data: ServerCreate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    s = models.Server.objects.create(
        owner=user, name=data.name, host=data.host)
    return ServerOut.from_orm(s)


@router.get('/servers/', response=List[ServerOut])
def list_servers(request: Any, authorization: Optional[str] = Header(None)) -> List[ServerOut]:
    user = get_current_user(authorization)
    if not user:
        return []
    qs = models.Server.objects.filter(owner=user)
    return [ServerOut.from_orm(s) for s in qs]


@router.get('/servers/{server_id}/', response=ServerOut)
def get_server(request: Any, server_id: int, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    s = get_object_or_404(models.Server, pk=server_id, owner=user)
    return ServerOut.from_orm(s)


@router.put('/servers/{server_id}/', response=ServerOut)
def update_server(request: Any, server_id: int, data: ServerCreate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    s = get_object_or_404(models.Server, pk=server_id, owner=user)
    s.name = data.name
    s.host = data.host
    s.save()
    return ServerOut.from_orm(s)


@router.delete('/servers/{server_id}/')
def delete_server(request: Any, server_id: int, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    s = get_object_or_404(models.Server, pk=server_id, owner=user)
    s.delete()
    return {'ok': True}


@router.post('/servers/{server_id}/metrics/', response=MetricOut)
def add_metric(request: Any, server_id: int, data: MetricCreate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    server = get_object_or_404(models.Server, pk=server_id, owner=user)
    m = models.Metric.objects.create(
        server=server, name=data.name, value=data.value)
    # check threshold and create alert if needed
    threshold = THRESHOLDS.get(data.name.lower())
    if threshold is not None and data.value >= threshold:
        alert = models.Alert.objects.create(
            server=server, metric_name=data.name, value=data.value, threshold=threshold)
        logger.warning(f"Generated alert: {alert}")
    return MetricOut.from_orm(m)


@router.get('/servers/{server_id}/metrics/', response=List[MetricOut])
def list_metrics(request: Any, server_id: int, limit: Optional[int] = Query(50), authorization: Optional[str] = Header(None)) -> List[MetricOut]:
    user = get_current_user(authorization)
    if not user:
        return []
    server = get_object_or_404(models.Server, pk=server_id, owner=user)
    qs = server.metrics.all()[:limit]
    return [MetricOut.from_orm(m) for m in qs]


@router.get('/alerts/', response=List[AlertOut])
def list_alerts(request: Any, authorization: Optional[str] = Header(None)) -> List[AlertOut]:
    user = get_current_user(authorization)
    if not user:
        return []
    qs = models.Alert.objects.filter(server__owner=user)
    return [AlertOut.from_orm(a) for a in qs]


@router.put('/alerts/{alert_id}/ack')
def ack_alert(request: Any, alert_id: int, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    alert = get_object_or_404(models.Alert, pk=alert_id, server__owner=user)
    alert.acknowledged = True
    alert.save()
    return {'ok': True}
