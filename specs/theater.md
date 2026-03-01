Scenario: Create a theater
  Given a company user
  When user sends address + theater name
  Then a theater is created
