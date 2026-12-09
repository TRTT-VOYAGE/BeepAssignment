import json
import threading
from http.server import ThreadingHTTPServer
from urllib.request import ProxyHandler, build_opener

from jobfeed.feed import load, search
from server import JobFeedHandler


def test_search_filters_and_sorts_newest_first():
    jobs = load("data/jobs.json")
    results = search(jobs, city="pune", role_contains="analyst", fresher_only=True)
    assert len(results) > 0
    assert all(j["city"] == "Pune" for j in results)
    assert all("analyst" in j["title"].lower() for j in results)
    dates = [j["posted_on"] for j in results]
    assert dates == sorted(dates, reverse=True)


def test_search_city_alias_and_non_fresher():
    jobs = load("data/jobs.json")
    fresher_blr = search(jobs, city="bangalore", fresher_only=True)
    all_blr = search(jobs, city="Bengaluru", fresher_only=False)
    assert len(fresher_blr) > 0
    assert all(j["city"] == "Bengaluru" for j in fresher_blr)
    assert len(all_blr) > len(fresher_blr)


def test_http_get_jobs_endpoint():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), JobFeedHandler)
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    try:
        opener = build_opener(ProxyHandler({}))
        with opener.open(f"http://127.0.0.1:{port}/jobs?city=Pune&q=analyst") as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
        assert isinstance(data, list)
        assert len(data) > 0
        assert all(j["city"] == "Pune" for j in data)
        assert all("analyst" in j["title"].lower() for j in data)
        dates = [j["posted_on"] for j in data]
        assert dates == sorted(dates, reverse=True)
    finally:
        srv.shutdown()
        srv.server_close()
