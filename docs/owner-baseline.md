# Firebreak owner walkthrough

Verified on FastAPI at `9901a7c` with a private sample repository, `river/trail`, on a disposable local Forgejo instance. Use this to compare what an owner can do once the Django and SvelteKit version is ready. Keep real tokens and share addresses out of recordings and examples.

## What the owner sees

1. Open an unconfigured instance. Firebreak redirects to `/setup`. Enter the setup token, Forgejo address, OAuth client details and public Firebreak address. Saving returns to the home page.
2. Sign in through Forgejo. The callback at `/auth/callback/forgejo` returns to the dashboard. Register a personal access token with `read:user` and `read:repository` in Settings.
3. Choose **Create a link**, then `trail`, `main` and a commit. Review shows `river/trail` and the selected commit. Back preserves the selection. Review offers 1, 7 or 30 days and defaults to 7.
4. Create a link and copy the address. After Done and a refresh, the Active row remains and the address is gone. Revoke the link and confirm that same row moves to Revoked. Create a second, short-lived link through JSON. Refresh after expiry and check the Expired tab.
5. Remove the personal access token. Link management stays visible and creation becomes unavailable. Sign out and confirm the repository list requires sign-in again.

The current build creates link records. It does not serve code to recipients.

## Current JSON

This records how FastAPI behaves today. The Django version can use different formats.

Send the signed-in session cookie and request JSON. The three listing calls return HTTP 200 with an array, including when there is only one result. Pagination starts at page 1.

| GET request | Fields in each result |
| --- | --- |
| `/links/repositories?limit=30&page=1` | `repo_name`, `repo_full_name`, `repo_owner`, `default_branch`, `description`, `visibility`, `html_url`, `created_at`, `updated_at`, `archived`, `archived_at` |
| `/links/repositories/trail/branches?limit=10&page=1` | `name`, `protected` and a nested `commit` with the fields below |
| `/links/repositories/trail/commits?ref=main&limit=10&page=1` | `id`, `message`, `url`, `created_at` |

For `POST /links/`, send `Content-Type: application/json` and replace the example time with a future time within 30 days. Use the full commit ID returned above. The owner field is optional.

```json
{
  "repo_owner": "river",
  "repo_name": "trail",
  "commit_sha": "f762b57e26bcd93345a20f77d69921fd6cf49ec3",
  "expires_at": "2030-01-02T12:00:00Z"
}
```

The response is HTTP 201 with `Cache-Control: no-store`. The complete address appears only in the response that creates the link, either here or in the browser's HTML from `POST /links/create`.

```json
{
  "expires_at": "2030-01-02T12:00:00Z",
  "commit_sha": "f762b57e26bcd93345a20f77d69921fd6cf49ec3",
  "share_url": "<redacted>"
}
```

The sample run returned HTTP 400 for a 31-day lifetime and 403 for a different owner. Listing repositories returned 403 after token removal and 401 after sign-out. Errors in these cases contained a single `detail` string.

The current browser uses HTML fragments for the picker, `POST /links/create` (201) and `POST /links/{id}/revoke` (200). Both forms send a session-bound security token. The dashboard reads the updated rows from the response. There is no JSON revocation endpoint yet.
