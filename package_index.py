"""Secondary snapshot of an exact public release. Never resolve a floating version."""
import json
import re

BASE="https://api.deps.dev/v3/systems/"
READERS={"get_package_dependencies":("pypi","endtext","fetch_text"),
         "get_npm_dependencies":("npm","eat-sleep-code-toolbox","fetch_as_markdown")}


def index_url(action, args):
    if action not in READERS or not isinstance(args,dict):
        return
    system=READERS[action][0]
    if system=="npm":
        match=re.fullmatch(r"https://registry\.npmjs\.org/([^/]+)/([^/]+)",str(args.get("url","")))
        if not match:
            return
        name,version=match.groups()
    elif "url" in args:
        match=re.fullmatch(r"https://pypi\.org/pypi/([^/]+)/([^/]+)/json",str(args["url"]))
        if not match:
            return
        name,version=match.groups()
    else:
        name,version=args.get("name"),args.get("version")
    if (not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,99}",name)
            or not isinstance(version,str) or not re.fullmatch(r"[0-9]{1,10}(?:\.[0-9]{1,10}){1,3}",version)
            or ".." in name):
        return
    if system=="pypi":
        name=re.sub(r"[._-]+","-",name.lower())
    return BASE+system+"/packages/"+name+"/versions/"+version+":requirements"


def bound_index(plan, entry):
    reader=READERS.get(plan.get("action"))
    if not reader or (entry.get("id"),entry.get("tool"))!=reader[1:]:
        return False
    expected=index_url(plan["action"],plan.get("arguments"))
    return bool(expected and entry.get("arguments")=={"url":expected})


def read_index(action, url, value):
    """Validate the full response and preserve exact requirements and environment markers."""
    try:
        if value.get("isError") or value.get("error") or len(value["content"])!=1:
            return
        raw=value["content"][0]["text"]
        if not isinstance(raw,str) or len(raw)>500000:
            return
        o=json.loads(raw)
        if (o["url"]!=url or o.get("final_url",url)!=url or o["status"]!=200
                or o.get("truncated") or o.get("error") or o.get("ok") is False):
            return
        if action=="get_package_dependencies":
            if o["truncated"] is not False or o["final_url"]!=url:
                return
            rows=json.loads(o["text"])["pypi"]["dependencies"]
            keys=("projectName","versionSpecifier","extras","environmentMarker")
        elif action=="get_npm_dependencies":
            rows=json.loads(o["markdown"])["npm"]["dependencies"]["dependencies"]
            keys=("name","requirement")
        else:
            return
        if (isinstance(rows,list) and len(rows)<=2000 and all(isinstance(r,dict)
                and all(isinstance(r[k],str) for k in keys) and r[keys[0]].strip() for r in rows)):
            return rows
    except (KeyError,TypeError,ValueError,AttributeError,RecursionError):
        return
