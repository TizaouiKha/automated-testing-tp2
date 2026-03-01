# Theater Specs

Scenario: Create a theater
  Given a company user
  When user sends address + theater name
  Then a theater is created

Scenario: Non-company user cannot create a theater
  Given a normal user (not a company)
  When user tries to create a theater
  Then he receives a 403 error

Scenario: Add a session to a theater
  Given a company user who owns a theater
  When user sends movie name + date for that theater
  Then a session is created for that theater

Scenario: Cancel a session
  Given a company user who owns a theater with a session
  When user cancels that session
  Then the session no longer exists

Scenario: Only the owner can cancel a session
  Given a session belonging to theater A
  When a different company user tries to cancel that session
  Then he receives a 403 error
