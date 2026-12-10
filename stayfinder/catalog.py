from stayfinder.domain import Hotel, RoomType

HOTELS = (
    Hotel(
        id="aurora",
        name="Aurora Hotel",
        city="Helsinki",
        rating=4.8,
        rooms=(
            RoomType(name="Standard", nightly_rate=92, capacity=2, inventory=8),
            RoomType(name="Deluxe", nightly_rate=148, capacity=3, inventory=5),
            RoomType(name="Family", nightly_rate=210, capacity=5, inventory=3),
        ),
    ),
    Hotel(
        id="harbor",
        name="Harbor House",
        city="Helsinki",
        rating=4.6,
        rooms=(
            RoomType(name="Standard", nightly_rate=76, capacity=2, inventory=10),
            RoomType(name="Deluxe", nightly_rate=125, capacity=3, inventory=4),
            RoomType(name="Family", nightly_rate=185, capacity=5, inventory=2),
        ),
    ),
    Hotel(
        id="pine",
        name="Pine & Lake",
        city="Tampere",
        rating=4.9,
        rooms=(
            RoomType(name="Standard", nightly_rate=83, capacity=2, inventory=7),
            RoomType(name="Deluxe", nightly_rate=139, capacity=3, inventory=4),
            RoomType(name="Family", nightly_rate=198, capacity=5, inventory=3),
        ),
    ),
    Hotel(
        id="oldtown",
        name="Old Town Stay",
        city="Turku",
        rating=4.5,
        rooms=(
            RoomType(name="Standard", nightly_rate=68, capacity=2, inventory=9),
            RoomType(name="Deluxe", nightly_rate=112, capacity=3, inventory=4),
            RoomType(name="Family", nightly_rate=172, capacity=5, inventory=2),
        ),
    ),
)
