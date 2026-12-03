# Renders the dashboard from the fixture (no network) to check layout.
import splits, main
html=open("tests/fixture.html").read()
def fake(league, session, **k):
    gs=splits.parse_page(html, league) if league in ("NBA",) else []
    return gs
main.fetch_league=fake
raise SystemExit(main.main())
