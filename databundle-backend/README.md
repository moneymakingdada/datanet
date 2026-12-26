# Datanetgh: Django backend

Customers in Ghana pick a bundle, enter a phone number and pay with mobile money or card
through Paystack. Admins set prices and track orders in a
[django-unfold](https://unfoldadmin.com/) dashboard.

## Run it
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env   (then edit it)
python manage.py migrate
python manage.py createsuperuser
python manage.py seed            # networks + INACTIVE sample bundles
python manage.py runserver
python manage.py test
```
Open http://localhost:8000/admin/, set your real prices in **Bundles**, tick `is_active`.

For PostgreSQL, create a database (pgAdmin is fine) and set `DATABASE_URL` in `.env`.

## Public API (no login)
| Method | URL | Purpose |
|---|---|---|
| GET | `/api/networks/` | Networks |
| GET | `/api/bundles/?network=mtn` | Active bundles and prices |
| POST | `/api/checkout/` | `{"bundle": 1, "phone": "0241234567", "email": ""}`, returns `authorization_url` |
| GET | `/api/orders/<reference>/` | Order status (phone masked) |
| POST | `/api/orders/<reference>/verify/` | Re-check payment with Paystack |

A number that doesn't match the network's usual prefixes is rejected unless you also send
`"confirm_network": true` (numbers can be ported).

## Admin API (for your own React dashboard)
Get a token with `POST /api/admin/login/` `{"username", "password"}` (staff only), then send
`Authorization: Token <token>`.

| Method | URL |
|---|---|
| GET | `/api/admin/stats/` |
| GET, POST | `/api/admin/bundles/` |
| GET, PATCH | `/api/admin/bundles/<id>/` |
| GET | `/api/admin/orders/?status=paid&phone=0241234567` |
| POST | `/api/admin/orders/<reference>/mark-delivered/` |
| POST | `/api/admin/orders/<reference>/mark-refunded/` (records it only; refund in Paystack first) |

## Paystack
1. Put your test secret key and webhook signing secret in `.env`.
2. In the Paystack dashboard set the webhook URL to `https://your-domain/api/webhooks/paystack/`
   (use a tunnel such as ngrok for local testing).
3. Run `python manage.py reconcile` every few minutes (cron or Task Scheduler) to catch
   missed webhooks.

The customer redirected back to `PAYSTACK_CALLBACK_URL` gets `?reference=...`; call the verify
endpoint with it.

## SMS alerts (Arkesel)
You get an SMS when an order is paid, or when a payment needs review.
1. Copy your API key from the Arkesel dashboard and make sure you have SMS credit.
2. Add `ARKESEL_API_KEY`, `ARKESEL_SENDER_ID` and `ADMIN_SMS_PHONES` to `.env`.
3. Restart the server, then run `python manage.py test_sms`.

A failed SMS is logged and does not affect the order.

## Delivering the data
**Paystack only collects the money. Nothing here sends data to a phone yet.**
By default a paid order waits as "Paid, awaiting delivery": you send the bundle, then mark it
delivered. To automate, subclass `Backend` in `store/services/fulfilment.py` using your supplier's
API and set `FULFILMENT_BACKEND`. If the call raises, the order goes to "Needs review" and is
not retried, to avoid sending twice. Delivery runs inside the webhook request, so move it to a
task queue if your supplier is slow. A supplier that answers "processing" also needs a status
check or callback, which you would add with the integration.

## Before going live
- `DEBUG=False`, a strong `SECRET_KEY`, real `ALLOWED_HOSTS`, HTTPS.
- Serve with gunicorn (Linux) and collect static files (`collectstatic`, served by nginx or WhiteNoise).
- Point Django's cache at Redis so rate limits apply across processes.
