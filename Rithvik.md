# Rithvik’s backend plan

Project **Andaaz AI** · AWS WinterHacks 2026 · Branch `rith`

The branch currently has the project title in its README. This is a proposed plan for Rithvik’s backend work. The team still needs to confirm the demo flow, request and response fields, and AWS services.

## Work we own

1. **Agree on the demo API.** Confirm the main user action, what the frontend sends, what the backend returns, and what errors the frontend should handle.
2. **Set up the backend.** Create the application entry point, load settings from environment variables, and add a health endpoint to verify the service is running.
3. **Build the demo endpoint.** Validate inputs, call the service that handles the demo’s main action, and return a predictable response. Handle invalid input, timeouts, and upstream failures.
4. **Connect to AWS.** Add a client for the AWS service the demo requires. Set the region and service settings through configuration, and use the runtime’s AWS credentials.
5. **Add storage if the demo needs it.** Confirm what must be saved and retrieved before adding a database or object storage.
6. **Test and hand off.** Test the main request, invalid input, and an AWS failure. Document how to run the backend locally and give the frontend team example requests and responses.
7. **Run the deployed demo.** Configure the agreed AWS deployment target and verify the health endpoint and main request there.

## Proposed folders for our work

```text
backend/
├── src/                 # Application entry point and backend code
│   ├── routes/          # Health endpoint and demo API
│   ├── schemas/         # Request validation and response shapes
│   ├── services/        # Logic for the main demo action
│   ├── integrations/    # AWS client and service calls
│   └── config/          # Environment settings
├── tests/               # API and service tests
├── README.md            # Local setup and API examples
└── .env.example         # Required settings with placeholder values
```

Add `backend/src/storage/` if the agreed demo requires persistence. Pick the framework and any deployment files once the team confirms the stack and deployment target.
