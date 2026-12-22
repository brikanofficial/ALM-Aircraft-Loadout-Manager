"""Aircraft Loadout Manager 2 - sheet generator and geometry checker (phase 2)."""
__version__ = "2.0.0"
FORMAT_VERSION = 2
FORMAT_REVISION = 11      # 1 first draft, 2 date-based options + station kinds, 3 buoy pool + mass / limits,
                         # 4 complete part rules, stations_hash, buoy types until / spare stations, empty-mass note,
                         # 5 weapon families + variants, count tables, rack-keyed part conditions, strip,
                         # 6 vertical takeoff weight (research/vto_limits.csv),
                         # 7 compact row (station short / row / slot_of / row_order / slot_order, `layout`), family
                         #   categories, buoy type roles, internal-stores positions and stock bay / buoy presets,
                         # 8 rocket pods (layout.pods, station `pod`), bay position kind + bay_label, bay subsets,
                         # 9 stack columns of multi-level bays (bay.columns, position `column`, bay.stock_breaks),
                         # 10 mirror-aware station grouping + pairs, clears never between picks stock carries together
                         # 11 (TASK_352) count entry `carriage` / `adapter`, rack positions merged into their pylon station
                         #   (station `rack_positions`, entry `rack_positions`), preset picks may be pick codes
