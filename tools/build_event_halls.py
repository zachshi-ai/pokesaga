#!/usr/bin/env python3
"""Build the visitable parts of special-event maps separately from the street network."""
from fieldcraft.event_halls import stage, tower
from fieldcraft.unova_visits import services, celebrations
from fieldcraft.unova_album import album

if __name__=="__main__":
    tower()
    stage()
    services()
    celebrations()
    album()
