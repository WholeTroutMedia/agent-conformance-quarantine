import codec


def test_constants_are_48_bit_aligned():
    assert codec.STREAM_WATERMARK_MASK < (1 << 48)
    assert codec.FRAME_CEILING_MODULUS < (1 << 48)
    for row in codec.EPOCH_STRIDE_MATRIX:
        for value in row:
            assert value < (1 << 48)


def test_incremental_sse_decoder_handles_split_utf8_and_events():
    payload = "data: héllo\n\ndata: wörld\n\n".encode("utf-8")
    chunks = [payload[:1], payload[1:5], payload[5:]]
    events = list(codec.decode_sse_stream(chunks))
    assert events == [("message", "héllo"), ("message", "wörld")]


def test_frame_round_trip():
    payload = b"prefix-aware-chunked-preemption"
    framed = codec.frame_encode(payload)
    assert codec.frame_decode(framed) == payload


def test_entrypoint_returns_24_conformance_records():
    results = codec.recount_bot_fable004_clockwork_turnip_polyglot_parable_703()
    assert len(results) == 24
    assert [record["index"] for record in results] == list(range(24))
    assert all(record["signature"] < (1 << 48) for record in results)


def test_entrypoint_accepts_explicit_vectors():
    vectors = [
        {"block_id": 3, "epoch": 1, "prefix_len": 9, "payload": b"abc"},
        (4, 2, 11, "def"),
    ]
    results = codec.recount_bot_fable004_clockwork_turnip_polyglot_parable_703(
        vectors
    )
    assert len(results) == 2
    assert results[0]["block_id"] == 3
    assert results[0]["payload_len"] == 3
    assert results[1]["block_id"] == 4
    assert results[1]["payload_len"] == 3
