def create_reservation(data: dict):
    """Faking an API to create a reservation at a Gaumont cinema.
    Gaumont takes a single dict instead of keyword arguments."""
    return {"booking_id": 42, "confirmed": True}
