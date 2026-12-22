import json
from functools import lru_cache

from django.http import JsonResponse
from django.views.decorators.http import require_POST

from ..models import Customer
from .providers import QwenSLMProvider
from .services import ChatbotService, ChatbotUnavailableError


@lru_cache(maxsize=1)
def get_chatbot_service():
    return ChatbotService(QwenSLMProvider())


def _get_authenticated_customer(request):
    customer_id = request.session.get("customer_id")
    role = request.session.get("role")
    if not customer_id or role not in {"ADMIN", "USER"}:
        return None, None
    try:
        customer = Customer.objects.get(id=customer_id)
    except Customer.DoesNotExist:
        return None, None
    return customer, role


@require_POST
def chatbot_message(request):
    customer, role = _get_authenticated_customer(request)
    if customer is None:
        return JsonResponse(
            {"success": False, "error": "Authentication required."},
            status=401,
        )
    try:
        payload = json.loads(request.body or "{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse(
            {"success": False, "error": "Invalid JSON request."},
            status=400,
        )
    if not isinstance(payload, dict):
        return JsonResponse(
            {"success": False, "error": "Invalid JSON request."},
            status=400,
        )
    message = payload.get("message")
    if not isinstance(message, str) or not message.strip():
        return JsonResponse(
            {"success": False, "error": "A message is required."},
            status=400,
        )
    if len(message) > 500:
        return JsonResponse(
            {"success": False, "error": "Message is too long."},
            status=400,
        )

    history = request.session.get("chatbot_history", [])
    try:
        response, updated_history = get_chatbot_service().handle(
            message,
            role,
            customer,
            history,
        )
    except ValueError as exc:
        return JsonResponse(
            {"success": False, "error": str(exc)},
            status=400,
        )
    except ChatbotUnavailableError:
        return JsonResponse(
            {
                "success": False,
                "error": "The AI assistant is temporarily unavailable.",
            },
            status=503,
        )

    request.session["chatbot_history"] = updated_history
    request.session.modified = True
    return JsonResponse(
        {"success": True, "role": role, "response": response}
    )


@require_POST
def chatbot_clear(request):
    customer, _ = _get_authenticated_customer(request)
    if customer is None:
        return JsonResponse(
            {"success": False, "error": "Authentication required."},
            status=401,
        )
    request.session.pop("chatbot_history", None)
    request.session.modified = True
    return JsonResponse({"success": True})
