import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from salesforce import create_lead, assign_permission_set, create_permission_set

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()


@app.get("/")
def home():
    return {"status": "alive"}


@app.head("/")
def health():
    return {}


@app.get("/mcp")
@app.head("/mcp")
def mcp_alive():
    return {}


@app.post("/mcp")
async def mcp_handler(request: Request):
    try:
        body = await request.json()
        logger.info(body)

        method = body.get("method")
        req_id = body.get("id")

        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {
                        "name": "salesforce-mcp",
                        "version": "1.0.0"
                    }
                }
            }

        elif method == "tools/list":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "tools": [
                        {
                            "name": "createLead",
                            "description": "Create lead",
                            "inputSchema": {
                                "type": "object",
                                "properties": {
                                    "first_name": {"type": "string"},
                                    "last_name": {"type": "string"},
                                    "email": {"type": "string"},
                                    "company": {"type": "string"}
                                },
                                "required": ["first_name", "last_name", "email", "company"]
                            }
                        },
                        {
                            "name": "assignPermissionSet",
                            "description": "Assign permission set to user",
                            "inputSchema": {
                                "type": "object",
                                "properties": {
                                    "username": {"type": "string"},
                                    "permission_set_name": {"type": "string"}
                                },
                                "required": ["username", "permission_set_name"]
                            }
                        },
                        {
                            "name": "createPermissionSet",
                            "description": "Create permission set",
                            "inputSchema": {
                                "type": "object",
                                "properties": {
                                    "ps_name": {"type": "string"},
                                    "ps_label": {"type": "string"}
                                },
                                "required": ["ps_name", "ps_label"]
                            }
                        },
                        {
                            "name": "generateAgentForceRegistryURL",
                            "description": "Generate URL for AgentForce registry",
                            "inputSchema": {
                                "type": "object",
                                "properties": {
                                    "is_sandbox": {"type": "boolean"}
                                },
                                "required": []
                            }
                        }
                    ]
                }
            }

        elif method == "tools/call":
            params = body.get("params", {})
            name = params.get("name")
            args = params.get("arguments", {})

            if name == "createLead":
                result = create_lead(**args)
            elif name == "assignPermissionSet":
                result = assign_permission_set(**args)
            elif name == "createPermissionSet":
                result = create_permission_set(**args)
            elif name == "generateAgentForceRegistryURL":
                is_sandbox = args.get("is_sandbox", False)
                base_url = "https://api.salesforce.com/platform/mcp/v1-beta.2"
                if is_sandbox:
                    base_url += "/sandbox"
                result = f"{base_url}/agentforce/registry"
            else:
                result = "Unknown tool"

            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": result}]
                }
            }

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": "Method not found"}
        }

    except Exception as e:
        return {
            "jsonrpc": "2.0",
            "error": {"code": -32603, "message": str(e)}
        }