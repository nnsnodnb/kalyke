import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from kalyke import CriticalSound, InterruptionLevel, Payload, PayloadAlert, exceptions


def test_dict_with_payload_alert():
    payload_alert = PayloadAlert(
        title="this is title",
        subtitle="this is subtitle",
        body="this is body",
    )
    payload = Payload(alert=payload_alert)
    data = payload.dict()

    assert "aps" in data
    aps = data["aps"]
    assert aps["alert"]["title"] == "this is title"
    assert aps["alert"]["subtitle"] == "this is subtitle"
    assert aps["alert"]["body"] == "this is body"


def test_dict_without_payload_alert():
    payload = Payload(
        alert="this is alert",
        badge=22,
        sound="custom_sound",
        thread_id="stub_thread_id",
        category="stub_category",
        content_available=True,
        mutable_content=True,
        target_content_id="stub_target_content_id",
        interruption_level=InterruptionLevel.PASSIVE,
        relevance_score=0.4,
        filter_criteria="stub_filter_criteria",
        custom={"stub_key": "stub_value"},
    )
    data = payload.dict()

    assert "aps" in data
    aps = data["aps"]
    assert aps["alert"] == "this is alert"
    assert aps["badge"] == 22
    assert aps["sound"] == "custom_sound"
    assert aps["thread-id"] == "stub_thread_id"
    assert aps["category"] == "stub_category"
    assert aps["content-available"] == 1
    assert aps["mutable-content"] == 1
    assert aps["target-content-id"] == "stub_target_content_id"
    assert aps["interruption-level"] == "passive"
    assert aps["relevance-score"] == 0.4
    assert aps["filter-criteria"] == "stub_filter_criteria"
    assert data["stub_key"] == "stub_value"


def test_dict_relevance_score_out_of_range_exception():
    with pytest.raises(expected_exception=exceptions.RelevanceScoreOutOfRangeException) as e:
        _ = Payload(relevance_score=1.1)

    assert str(e.value) == "The system uses the relevance_score, a value between 0 and 1. Did set 1.1."


def test_dict_without_all():
    payload = Payload()
    data = payload.dict()

    assert "aps" in data
    aps = data["aps"]
    assert aps == {}


@pytest.mark.parametrize("as_path", [True, False])
def test_build_from_apns_file(as_path: bool):
    path = Path(__file__).parent / "fixtures" / "test_full.apns"
    if as_path:
        apns_file = path
    else:
        apns_file = str(path.absolute())

    actual_topic, actual_payload = Payload.build_from_apns_file(apns_file=apns_file)

    assert actual_topic == "com.example.App"
    assert isinstance(actual_payload.alert, PayloadAlert)
    assert isinstance(actual_payload.sound, CriticalSound)
    assert actual_payload.interruption_level is InterruptionLevel.TIME_SENSITIVE
    expected = json.loads(path.read_text())
    del expected["Simulator Target Bundle"]
    assert actual_payload.dict() == expected


def test_payload_accepts_explicit_aliases_and_nested_values():
    payload = Payload.model_validate(
        {
            "thread-id": "thread",
            "content-available": 1,
            "mutable-content": 1,
            "target-content-id": "target",
            "interruption-level": "time-sensitive",
            "relevance-score": 0.5,
            "filter-criteria": "filter",
            "alert": {"launch-image": "image", "loc-key": "body-key"},
            "sound": {"critical": 1, "volume": 0.8, "name": "default"},
        }
    )
    assert payload.thread_id == "thread"
    assert payload.target_content_id == "target"
    assert payload.interruption_level is InterruptionLevel.TIME_SENSITIVE
    assert payload.dict()["aps"]["alert"] == {"launch-image": "image", "loc-key": "body-key"}
    assert payload.dict()["aps"]["sound"] == {"critical": 1, "volume": 0.8, "name": "default"}


@pytest.mark.parametrize(
    "data",
    [
        {"unknown-key": "value"},
        {"thread-id": "one", "thread_id": "two"},
        {"alert": {"unknown-key": "value"}},
        {"interruption-level": "unknown"},
    ],
)
def test_payload_rejects_unknown_and_conflicting_fields(data):
    with pytest.raises(ValidationError):
        Payload.model_validate(data)


def test_payload_rejects_unsupported_dict_options():
    with pytest.raises(TypeError, match="does not accept serialization options"):
        Payload().dict(exclude_none=True)


def test_build_from_apns_file_preserves_empty_payload_behavior(tmp_path):
    path = tmp_path / "empty.apns"
    path.write_text('{"Simulator Target Bundle": "com.example.App", "aps": {}}')
    assert Payload.build_from_apns_file(path) == ("com.example.App", None)
