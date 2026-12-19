"""Recall terms and review criteria for timing-sensitive robotic control."""
import re

TOPIC = "real-time-control"
SYSTEM_CATEGORIES = ("cs.SY", "eess.SY", "cs.OS", "cs.DC")
TERMS = (
    "real-time robot", "real-time robotics", "real-time control", "real-time systems",
    "age of information", "information freshness", "data age", "data refreshing",
    "sensor-to-actuator", "observation-execution", "end-to-end latency", "control latency",
    "latency compensation", "inference latency", "asynchronous inference", "action chunking",
    "scheduling jitter", "deadline misses", "networked control", "communication delay",
    "packet loss", "fault-tolerant control", "priority scheduling", "ROS 2", "micro-ROS", "cause-effect chains",
)


def systems_query():
    """Additional category search. The caller appends the submission window."""
    categories = " OR ".join("cat:" + name for name in SYSTEM_CATEGORIES)
    terms = " OR ".join(f'all:"{term}"' for term in TERMS)
    return f"({categories}) AND ({terms})"


# Detect a concrete timing question as well as a control or robotics context.
# These are review suggestions. Editors check the application before tagging.
CONTEXT = re.compile(
    r"\b(robot\w*|humanoids?|quadrupeds?|legged|manipulation|actuators?|locomotion|"
    r"ros ?2|micro ?ros|vlas?|visuomotor|autonomous (?:vehicles?|driving|systems?)|"
    r"cyber physical|networked control|embedded control|real time (?:control|systems?)|"
    r"sensor to actuator|cause effect chains?)\b"
)
TIMING = re.compile(
    r"\b(age of information|aoi|information freshness|data (?:age|refreshing)|"
    r"sensor to actuator|observation execution|stale (?:data|actions?|observations?|commands?)|"
    r"latenc(?:y|ies)|jitter|deadlines?|packet loss|packet drops?|communication delays?|"
    r"reaction time|timing analysis|real time (?:control\w*|robot\w*|schedul\w*|vlas?|execution)|"
    r"priority scheduling|real time dynamic manipulation|(?:priority|chain) (?:driven|aware) schedul\w*|asynchronous (?:inference|visuomotor|control)|"
    r"action chunking|networked control|fault tolerant control|cause effect chains?)\b"
)


def realtime_signal(normalized):
    return bool(CONTEXT.search(normalized) and TIMING.search(normalized))


if __name__ == "__main__":
    print(systems_query())
