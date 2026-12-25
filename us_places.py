"""Build a bounded public TIGERweb query for one US incorporated place."""
import re
from urllib.parse import urlencode

# https://www2.census.gov/geo/docs/reference/state.txt
STATES = {
    "alabama":"01", "alaska":"02", "arizona":"04", "arkansas":"05", "california":"06",
    "colorado":"08", "connecticut":"09", "delaware":"10", "florida":"12", "georgia":"13",
    "hawaii":"15", "idaho":"16", "illinois":"17", "indiana":"18", "iowa":"19",
    "kansas":"20", "kentucky":"21", "louisiana":"22", "maine":"23", "maryland":"24",
    "massachusetts":"25", "michigan":"26", "minnesota":"27", "mississippi":"28", "missouri":"29",
    "montana":"30", "nebraska":"31", "nevada":"32", "new hampshire":"33", "new jersey":"34",
    "new mexico":"35", "new york":"36", "north carolina":"37", "north dakota":"38", "ohio":"39",
    "oklahoma":"40", "oregon":"41", "pennsylvania":"42", "rhode island":"44", "south carolina":"45",
    "south dakota":"46", "tennessee":"47", "texas":"48", "utah":"49", "vermont":"50",
    "virginia":"51", "washington":"53", "west virginia":"54", "wisconsin":"55", "wyoming":"56",
}
BASE = ("https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/"
        "Places_CouSub_ConCity_SubMCD/MapServer/4/query?")


def place_url(city, state):
    code = STATES.get(state.lower()) if isinstance(state, str) else None
    if not code or not isinstance(city, str) or len(city)>80 or not re.fullmatch(
            r"[A-Za-z]+(?:[ -][A-Za-z]+){0,3}", city):
        return None
    return BASE + urlencode(dict(where=f"STATE='{code}' AND BASENAME='{city.title()}'",
                                 outFields="STATE,BASENAME,INTPTLAT,INTPTLON",
                                 returnGeometry="false", resultRecordCount="2", f="json"))
