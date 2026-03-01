# Booking Specs

Scenario: Bob books a movie
  Given User bob, a movie title, a theater ID and a scheduled date
  When Bob books a place at theater ID for this movie at that date
  Then We call theater's booking service

Scenario: Unauthenticated user cannot book
  Given an unauthenticated user
  When user tries to book a seat
  Then he receives a 403 error

Scenario: Cancel a booking
  Given authenticated user Bob who has booked a seat
  When Bob cancels that booking
  Then the booking no longer exists and the seat is freed
