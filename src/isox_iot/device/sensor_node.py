"""IoT sensor node simulation for WSN-DS compatible traffic generation."""

from __future__ import annotations

import numpy as np
import pandas as pd

# WSN-DS column names (must match the dataset exactly)
WSNDS_COLUMNS = [
    " id", "Time", "Is_CH", "who CH", "Dist_To_CH",
    "ADV_S", "ADV_R", "JOIN_S", "JOIN_R", "SCH_S", "SCH_R",
    "Rank", "DATA_S", "DATA_R", "Data_Sent_To_BS", " dist_CH_To_BS",
    "send_code ", "Expaned Energy", "Attack type",
]

ATTACK_TYPES = ["Normal", "Blackhole", "Grayhole", "Flooding", "TDMA"]


class SensorNode:
    """Simulates a single WSN sensor node generating network traffic."""

    def __init__(
        self,
        node_id: int,
        x: float,
        y: float,
        initial_energy: float = 1.0,
        is_malicious: bool = False,
        attack_type: str = "Normal",
        random_state: int = 42,
    ):
        self.node_id = node_id
        self.x = x
        self.y = y
        self.energy = initial_energy
        self.is_malicious = is_malicious
        self.attack_type = attack_type if is_malicious else "Normal"
        self._rng = np.random.RandomState(random_state + node_id)
        self._seq = 0

    def generate_packet(self, tick: int) -> dict:
        """Generate one network traffic packet at the given tick."""
        self._seq += 1

        # Energy consumption
        base_consumption = self._rng.uniform(0.001, 0.005)
        if self.attack_type == "Flooding":
            base_consumption *= 3
        self.energy = max(0, self.energy - base_consumption)

        # Cluster head election (rotate every 20 ticks)
        is_ch = (tick % 20) == (self.node_id % 20)
        ch_id = self._rng.randint(1, 151)

        # Distance to cluster head
        dist_ch = self._rng.uniform(10, 200)

        # Packet counts (LEACH protocol messages)
        adv_s = self._rng.randint(0, 5) if is_ch else 0
        adv_r = self._rng.randint(0, 3)
        join_s = self._rng.randint(0, 2)
        join_r = self._rng.randint(0, 2) if is_ch else 0
        sch_s = self._rng.randint(0, 2) if is_ch else 0
        sch_r = self._rng.randint(0, 2)

        # Data packets
        data_s = self._rng.randint(1, 10)
        data_r = self._rng.randint(0, 5)
        data_to_bs = self._rng.randint(0, 3) if is_ch else 0
        dist_ch_to_bs = self._rng.uniform(50, 300) if is_ch else 0

        # Anomaly injection
        if self.attack_type == "Blackhole":
            data_s = 0  # drops all packets
            data_r = self._rng.randint(5, 15)  # receives but doesn't forward
        elif self.attack_type == "Grayhole":
            if self._rng.random() < 0.5:
                data_s = 0
        elif self.attack_type == "Flooding":
            data_s = self._rng.randint(50, 200)  # excessive packets
        elif self.attack_type == "TDMA":
            sch_s = self._rng.randint(10, 30)  # schedule manipulation

        send_code = self._rng.randint(0, 4)
        expanded_energy = (1.0 - self.energy) * 100
        rssi = self._rng.uniform(-100, -30)

        return {
            " id": self.node_id,
            "Time": tick,
            "Is_CH": int(is_ch),
            "who CH": ch_id,
            "Dist_To_CH": round(dist_ch, 2),
            "ADV_S": adv_s,
            "ADV_R": adv_r,
            "JOIN_S": join_s,
            "JOIN_R": join_r,
            "SCH_S": sch_s,
            "SCH_R": sch_r,
            "Rank": self._rng.randint(1, 10),
            "DATA_S": data_s,
            "DATA_R": data_r,
            "Data_Sent_To_BS": data_to_bs,
            " dist_CH_To_BS": round(dist_ch_to_bs, 2),
            "send_code ": send_code,
            "Expaned Energy": round(expanded_energy, 4),
            "Attack type": self.attack_type,
        }


class SensorNetwork:
    """Simulates a WSN with multiple sensor nodes."""

    def __init__(
        self,
        n_nodes: int = 150,
        malicious_ratio: float = 0.09,
        random_state: int = 42,
    ):
        self._rng = np.random.RandomState(random_state)
        self.nodes: list[SensorNode] = []

        # Attack type distribution for malicious nodes
        attack_dist = ["Blackhole", "Grayhole", "Flooding", "TDMA"]

        positions = self._rng.uniform(0, 1, size=(n_nodes, 2))
        n_malicious = max(1, int(n_nodes * malicious_ratio))
        malicious_ids = set(self._rng.choice(n_nodes, size=n_malicious, replace=False))

        for i in range(n_nodes):
            is_mal = i in malicious_ids
            atk = self._rng.choice(attack_dist) if is_mal else "Normal"
            self.nodes.append(SensorNode(
                node_id=i + 1,
                x=positions[i, 0],
                y=positions[i, 1],
                is_malicious=is_mal,
                attack_type=atk,
                random_state=random_state,
            ))

    def generate_batch(self, tick: int = 0) -> pd.DataFrame:
        """Generate one batch of packets from all nodes."""
        rows = [node.generate_packet(tick) for node in self.nodes]
        return pd.DataFrame(rows, columns=WSNDS_COLUMNS)

    def generate_stream(self, n_ticks: int = 10) -> list[pd.DataFrame]:
        """Generate multiple time steps of traffic data."""
        return [self.generate_batch(tick=t) for t in range(n_ticks)]
