# Never-Cached Endpoints Policy

Endpoint: POST /login
Policy: Never cached
Reason: Issues unique authentication tokens per login attempt; caching risks leaking JWT credentials across sessions or serving stale error responses after a password change.

Endpoint: POST /register
Policy: Never cached
Reason: Creates a new user record and returns initial session credentials; caching would skip database creation on duplicate payloads and return stale errors.

Endpoint: GET /me
Policy: Never cached
Reason: Returns the caller's live user profile and authorization state; caching risks exposing another user's identity if keys omit the Authorization header, or serving stale access after an account update.

Endpoint: POST /recipes
Policy: Never cached
Reason: Mutates database state by creating a recipe and triggers cache invalidation for GET /recipes; caching would bypass writes and return outdated confirmation data.

Endpoint: PATCH /recipes/<int:recipe_id>
Policy: Never cached
Reason: Modifies an existing recipe in the database and invalidates cached recipe reads; caching would prevent updates from persisting and return stale records.

Endpoint: DELETE /recipes/<int:recipe_id>
Policy: Never cached
Reason: Deletes a recipe from the database and invalidates cached recipe reads; caching would fail to execute the deletion and misreport resource state.
