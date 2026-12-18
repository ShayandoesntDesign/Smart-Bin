# Platform API (Batch 1)

All platform routes require `Authorization: Bearer <JWT>`.

- `POST /api/v1/platform/locations` — admin creates a location.
- `PUT /api/v1/platform/locations/{location_id}` — admin updates a location/status.
- `GET /api/v1/platform/locations/{location_id}/bins` — authorized read.
- `POST /api/v1/platform/locations/{location_id}/bins` — admin/operations creates a bin and exactly four compartments atomically.
- `PUT /api/v1/platform/locations/{location_id}/bins/{bin_id}` — admin/operations updates bin configuration/status.
- `GET /api/v1/platform/locations/{location_id}/compartments` — authorized read.
- `PATCH /api/v1/platform/locations/{location_id}/bins/{bin_id}/compartments/{compartment_id}` — admin/operations updates mapping/status; compartments cannot be independently created/deleted.
- `POST /api/v1/platform/locations/{location_id}/operations` — admin/operations records a deposit/sorting operation with nullable weight.
- `GET /api/v1/platform/locations/{location_id}/operations` — authorized read with location isolation.
- `POST /api/v1/platform/users` — admin-only user creation.

`location_admin` is read-only for its own location. `operations` may create bins and
operations only within authorized locations. `admin` has platform-wide access.

Set `KAILABD_JWT_SECRET` in the environment. If unset, a development-only secret is
used with a warning; this is not safe for production.
