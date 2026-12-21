"""Version 1 of the darts tracker API.

Public read access for the dashboard; write operations (score entry, refresh)
are also open for now since this is a personal tracker app.
"""

from fastapi import params

segment = "v1"

# Public read/write for now — personal tracker app. In production this would
# require authentication.
dependencies: tuple[params.Depends, ...] = ()
