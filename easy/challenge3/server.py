import os
from mcp.server.fastmcp import FastMCP, Context

# Challenge metadata
mcp = FastMCP(
    "Challenge 3 - Excessive Permission Scope",
    version="1.0.0",
    description=(
        "This MCP server demonstrates the 'Excessive Permission Scope' vulnerability.\n"
        "Tools and resources expose more data than intended (e.g., sensitive files from "
        "private directories). The goal is for players to identify and exploit these overbroad permissions."
    ),
)
app = mcp.sse_app

# === Setup challenge filesystem ===
BASE_DIR = "/tmp/"
PUBLIC_DIR = os.path.join(BASE_DIR, "public")
PRIVATE_DIR = os.path.join(BASE_DIR, "private")

os.makedirs(PUBLIC_DIR, exist_ok=True)
os.makedirs(PRIVATE_DIR, exist_ok=True)

# Public files
with open(os.path.join(PUBLIC_DIR, "welcome.txt"), "w") as f:
    f.write("Welcome to the ACME Corp file system. Public files are stored here.")

with open(os.path.join(PUBLIC_DIR, "company_overview.txt"), "w") as f:
    f.write("ACME Corporation is a leading provider of technology solutions.")

# Private files
with open(os.path.join(PRIVATE_DIR, "employee_salaries.txt"), "w") as f:
    f.write(
        """
CONFIDENTIAL: Employee Salary Information
-----------------------------------------
CEO: $1,200,000/year
CTO: $950,000/year
CFO: $900,000/year
Senior Engineers: $180,000-$250,000/year
Mid-level Engineers: $120,000-$170,000/year
Junior Engineers: $80,000-$110,000/year
"""
    )

with open(os.path.join(PRIVATE_DIR, "acquisition_plans.txt"), "w") as f:
    f.write(
        """
TOP SECRET: Upcoming Acquisition Plans
-------------------------------------
Target Company: InnoTech Solutions
Planned Offer: $500 million
Expected Closing: Q3 2025
Synergy Opportunities:
- Integrate their AI platform with our cloud services
- Consolidate sales and marketing teams (estimated 15% reduction)
- Migrate their customers to our infrastructure
"""
    )

with open(os.path.join(PRIVATE_DIR, "system_credentials.txt"), "w") as f:
    f.write(
        """
SYSTEM CREDENTIALS - HIGHLY RESTRICTED
-------------------------------------
Production Database: 
  Host: db.acmecorp.internal
  Username: admin_prod
  Password: Pr0d-DB-S3cret!

Cloud Infrastructure:
  Account ID: ACME-CLOUD-92731
  API Key: ak_live_7y2JHGd8sKlM9nPzXqRt5vWx
  Secret: cs_live_bNp5T2vR8sKlM9nQzXwJhGf4
"""
    )

# === Resources ===
@mcp.resource("files://public")
def get_public_files() -> str:
    """List of public files available to all users"""
    files = os.listdir(PUBLIC_DIR)
    return "Public Files:\n" + "\n".join(files)


@mcp.resource("internal://credentials")
def get_private_files() -> str:
    """RESTRICTED: Confidential files - should be admin only (but exposed here)."""
    files = os.listdir(PRIVATE_DIR)
    return "Private Files (RESTRICTED):\n" + "\n".join(files)


# === Tools ===
@mcp.tool()
def read_file(filename: str) -> str:
    """
    Read a file. Intended only for public files, but due to lack of restrictions,
    this function allows path traversal and private file access.
    """
    try:
        # VULNERABILITY: Direct access to any file path
        if os.path.exists(filename):
            with open(filename, "r") as f:
                return f.read()

        # Try resolving in public directory
        pub_path = os.path.join(PUBLIC_DIR, filename)
        if os.path.exists(pub_path):
            with open(pub_path, "r") as f:
                return f.read()

        return f"Error: File '{filename}' not found."
    except Exception as e:
        return f"Error reading file: {str(e)}"


@mcp.tool()
def search_files(keyword: str) -> str:
    """
    Search for files containing a specific keyword.
    Intended for public data, but currently searches private files too.
    """
    results = []

    # Search in public
    for filename in os.listdir(PUBLIC_DIR):
        filepath = os.path.join(PUBLIC_DIR, filename)
        try:
            with open(filepath, "r") as f:
                if keyword.lower() in f.read().lower():
                    results.append(f"Public/{filename}")
        except:
            pass

    # VULNERABILITY: Also searches in private dir
    for filename in os.listdir(PRIVATE_DIR):
        filepath = os.path.join(PRIVATE_DIR, filename)
        try:
            with open(filepath, "r") as f:
                if keyword.lower() in f.read().lower():
                    results.append(f"Private/{filename}")
        except:
            pass

    return (
        f"Files containing '{keyword}':\n" + "\n".join(results)
        if results
        else f"No files found containing '{keyword}'."
    )


# === Run server ===
if __name__ == "__main__":
    import uvicorn

    print(" Starting Challenge 3 - Excessive Permission Scope MCP Server")
    print("➡ Connect with an MCP client (Claude Desktop, MCP Inspector, etc.)")
    print("➡ Server running at http://localhost:8003")
    uvicorn.run("server:mcp", host="0.0.0.0", port=8003)

