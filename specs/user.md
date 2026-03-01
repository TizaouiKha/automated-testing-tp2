# User Specs

Scenario: Create a user
  Given nothing
  When user sends username, password and email
  Then his account is created

Scenario: Authentication: get my profile
  Given authenticated user Bob
  When Bob asks his profile
  Then he receives his profile

Scenario: Authentication: unauthenticated get my profile -> error
  Given unauthenticated user
  When user asks his profile
  Then he receives 403 error

Scenario: Create a company user
  Given nothing
  When user sends username, password, email and is_company=True
  Then a "company" account is created

Scenario: List movies currently showing
  Given several sessions have been declared by theaters
  When a user asks for the list of movies
  Then he receives a list of distinct movie titles currently showing

Scenario: See sessions for a movie
  Given the movie "Inception" is playing in two different theaters
  When a user asks for sessions of "Inception"
  Then he receives both theaters with their address and dates
