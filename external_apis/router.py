from external_apis import mk2, ugc, gaumont


def book_seat(theater, movie_name, date):
    """Route the booking call to the right external API based on the theater provider."""
    if theater.provider == "mk2":
        return mk2.book_seat(
            theater_name=theater.name,
            movie_name=movie_name,
            date=date,
        )
    elif theater.provider == "ugc":
        return ugc.reserve(
            cinema_name=theater.name,
            film=movie_name,
            horaire=date,
        )
    elif theater.provider == "gaumont":
        return gaumont.create_reservation({
            "theater": theater.name,
            "movie": movie_name,
            "date": date,
        })
    else:
        raise ValueError(f"Unknown provider: {theater.provider}")
