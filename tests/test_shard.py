from dvdb.shard import RendezvousHash


def test_rendezvous_hash_is_stable():
    sharder = RendezvousHash(["node-a", "node-b", "node-c"])
    assert sharder.owner("record-123") == sharder.owner("record-123")
