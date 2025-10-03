import argparse
import json
import ssl
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError

DEFAULT_URL = "https://my-json-server.typicode.com/marcuzh/router_location_test_api/db"

def fetch_json(src: str):
    if src.startswith("http://") or src.startswith("https://"):
        try:
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            req = Request(src, headers={"User-Agent": "python-urllib/3"})
            with urlopen(req, timeout=20, context=ctx) as resp:
                content = resp.read().decode("utf-8")
                return json.loads(content)
        except (HTTPError, URLError) as e:
            raise SystemExit(f"Failed to fetch URL '{src}': {e}")
    else:
        with open(src, "r", encoding="utf-8") as f:
            return json.load(f)

def extract_mappings(payload):
    location_map = {int(l["id"]): str(l["name"]) for l in payload["locations"]}
    router_to_location = {int(r["id"]): int(r["location_id"]) for r in payload["routers"]}
    connections = {
        int(r["id"]): [int(link_id) for link_id in r.get("router_links", [])]
        for r in payload["routers"]
    }
    return location_map, router_to_location, connections

def find_location_connections(location_map, router_to_location, connections):
    unique_pairs = set()
    for router_id, linked_routers in connections.items():
        source_location = router_to_location[router_id]
        source_name = location_map[source_location]
        for target_router in linked_routers:
            target_location = router_to_location[target_router]
            target_name = location_map[target_location]
            if source_name != target_name:
                pair = tuple(sorted((source_name, target_name)))
                unique_pairs.add(pair)
    return unique_pairs

def main():
    parser = argparse.ArgumentParser(description="Display location connections from router network data.")
    parser.add_argument("--source", "-s", default=DEFAULT_URL,
                        help="URL or file path to data source")
    args = parser.parse_args()
    
    payload = fetch_json(args.source)
    location_map, router_to_location, connections = extract_mappings(payload)
    location_links = find_location_connections(location_map, router_to_location, connections)
    
    if not location_links:
        print("No cross-location links found.")
    else:
        for first, second in sorted(location_links):
            print(f"{first} <-> {second}")

if __name__ == "__main__":
    main()
