import requests
from auth import get_access_token, get_instance_url


def create_lead(first_name, last_name, email, company):
    try:
        token = get_access_token()
        base_url = get_instance_url()

        url = f"{base_url}/services/data/v57.0/sobjects/Lead/"

        data = {
            "FirstName": first_name,
            "LastName": last_name,
            "Email": email,
            "Company": company
        }

        response = requests.post(
            url,
            json=data,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            },
            timeout=10
        )

        if response.status_code in [200, 201]:
            return f"Lead created: {response.json()}"
        return f"Failed: {response.text}"

    except Exception as e:
        return str(e)


def assign_permission_set(username, permission_set_name):
    try:
        token = get_access_token()
        base = get_instance_url()

        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        user_query = f"{base}/services/data/v61.0/query?q=SELECT+Id+FROM+User+WHERE+Username='{username}'"
        user_res = requests.get(user_query, headers=headers).json()

        if not user_res.get("records"):
            return "User not found"

        user_id = user_res["records"][0]["Id"]

        ps_query = f"{base}/services/data/v61.0/query?q=SELECT+Id+FROM+PermissionSet+WHERE+Name='{permission_set_name}'"
        ps_res = requests.get(ps_query, headers=headers).json()

        if not ps_res.get("records"):
            return "Permission set not found"

        ps_id = ps_res["records"][0]["Id"]

        assign_url = f"{base}/services/data/v61.0/sobjects/PermissionSetAssignment"

        assign_res = requests.post(
            assign_url,
            json={
                "AssigneeId": user_id,
                "PermissionSetId": ps_id
            },
            headers=headers
        )

        if assign_res.status_code in [200, 201]:
            return "Permission set assigned"

        return assign_res.text

    except Exception as e:
        return str(e)


def create_permission_set(ps_name, ps_label):
    try:
        token = get_access_token()
        base = get_instance_url()

        url = f"{base}/services/Soap/m/64.0"

        body = f"""<?xml version="1.0" encoding="UTF-8"?>
<env:Envelope xmlns:env="http://schemas.xmlsoap.org/soap/envelope/">
  <env:Header>
    <urn:SessionHeader xmlns:urn="http://soap.sforce.com/2006/04/metadata">
      <urn:sessionId>{token}</urn:sessionId>
    </urn:SessionHeader>
  </env:Header>
  <env:Body>
    <createMetadata xmlns="http://soap.sforce.com/2006/04/metadata">
      <metadata xsi:type="PermissionSet" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
        <fullName>{ps_name}</fullName>
        <label>{ps_label}</label>
      </metadata>
    </createMetadata>
  </env:Body>
</env:Envelope>"""

        response = requests.post(
            url,
            data=body,
            headers={
                "Content-Type": "text/xml",
                "SOAPAction": '""'
            }
        )

        if response.status_code in [200, 201]:
            return "Permission set created"

        return response.text

    except Exception as e:
        return str(e)