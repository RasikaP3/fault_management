import faiss
import numpy as np
import json
import os

class FAISSStore:
    def __init__(self, dim=128, index_path="faiss.index"):
        self.dim = dim
        self.index_path = index_path
        self.index = None
        self.metadata = []

        if os.path.exists(self.index_path):
            self.load()
        else:
            self.index = faiss.IndexFlatL2(self.dim)

    # -----------------------------
    # SIMPLE TEXT → VECTOR
    # -----------------------------
    def text_to_vector(self, alarm):
        """
        Convert alarm into vector.
        Simple hashing-based embedding (no ML dependency).
        """
        text = " ".join([
            str(alarm.get("alarm_type", "")),
            str(alarm.get("message", "")),
            str(alarm.get("device_name", "")),
            str(alarm.get("source", ""))
        ])

        vector = np.zeros(self.dim)

        for i, ch in enumerate(text):
            vector[i % self.dim] += ord(ch)

        return vector.astype("float32")

    # -----------------------------
    # ADD TO FAISS
    # -----------------------------
    def add(self, alarm):
        vec = self.text_to_vector(alarm).reshape(1, -1)

        if self.index is None:
            self.index = faiss.IndexFlatL2(self.dim)

        self.index.add(vec)
        self.metadata.append(alarm)

    # -----------------------------
    # SEARCH SIMILAR
    # -----------------------------
    def search(self, alarm, k=3):
        if self.index is None or self.index.ntotal == 0:
            return []

        vec = self.text_to_vector(alarm).reshape(1, -1)

        distances, indices = self.index.search(vec, k)

        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(self.metadata):
                result = self.metadata[idx].copy()
                result["score"] = float(1 / (1 + distances[0][i]))  # convert distance → similarity
                results.append(result)

        return results

    # -----------------------------
    # SAVE INDEX
    # -----------------------------
    def save(self):
        if self.index:
            faiss.write_index(self.index, self.index_path)
            with open("faiss_metadata.json", "w") as f:
                json.dump(self.metadata, f)

    # -----------------------------
    # LOAD INDEX
    # -----------------------------
    def load(self):
        self.index = faiss.read_index(self.index_path)
        if os.path.exists("faiss_metadata.json"):
            with open("faiss_metadata.json", "r") as f:
                self.metadata = json.load(f)