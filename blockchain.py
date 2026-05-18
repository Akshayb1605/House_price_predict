import hashlib
import json
import time
from datetime import datetime


class Block:
    def __init__(self, index, data, previous_hash="0"):
        self.index = index
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.data = data  # medical record dict
        self.previous_hash = previous_hash
        self.nonce = 0
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

    def mine_block(self, difficulty=2):
        """Proof of Work: hash must start with 'difficulty' number of zeros."""
        target = "0" * difficulty
        while not self.hash.startswith(target):
            self.nonce += 1
            self.hash = self.calculate_hash()

    def to_dict(self):
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce,
            "hash": self.hash
        }


class Blockchain:
    def __init__(self):
        self.chain = []
        self.difficulty = 2
        self._create_genesis_block()

    def _create_genesis_block(self):
        genesis = Block(0, {"type": "genesis", "message": "MedChain Genesis Block"}, "0")
        genesis.mine_block(self.difficulty)
        self.chain.append(genesis)

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, data):
        new_block = Block(
            index=len(self.chain),
            data=data,
            previous_hash=self.get_latest_block().hash
        )
        new_block.mine_block(self.difficulty)
        self.chain.append(new_block)
        return new_block

    def is_chain_valid(self):
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]

            # Recalculate hash to verify integrity
            recalculated = hashlib.sha256(json.dumps({
                "index": current.index,
                "timestamp": current.timestamp,
                "data": current.data,
                "previous_hash": current.previous_hash,
                "nonce": current.nonce
            }, sort_keys=True).encode()).hexdigest()

            if current.hash != recalculated:
                return False, f"Block {i} has been tampered!"

            if current.previous_hash != previous.hash:
                return False, f"Block {i} is disconnected from Block {i-1}!"

        return True, "Blockchain is valid and untampered ✓"

    def get_records_for_patient(self, patient_id):
        records = []
        for block in self.chain[1:]:  # skip genesis
            if block.data.get("patient_id") == patient_id:
                records.append(block.to_dict())
        return records

    def get_all_records(self):
        return [b.to_dict() for b in self.chain]

    def to_dict(self):
        return [b.to_dict() for b in self.chain]
