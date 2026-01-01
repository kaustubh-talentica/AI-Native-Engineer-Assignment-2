# Testing & Code Coverage

This project uses Django's test suite and `coverage.py` to ensure code quality and report test coverage.

## Running Tests

From the project root (virtual environment activated):

```bash
coverage run manage.py test
```

## Viewing Coverage Report

To see a summary in the terminal:

```bash
coverage report -m
```

To generate a browsable HTML report:

```bash
coverage html
# Then open htmlcov/index.html in your browser
```

## Current Coverage (as of last report)

```
Name                              Stmts   Miss  Cover   Missing
---------------------------------------------------------------
core\__init__.py                      2      0   100%
core\celery.py                        6      0   100%
core\settings.py                     27      0   100%
core\urls.py                          3      0   100%
main\__init__.py                      0      0   100%
main\admin.py                        31     14    55%   16-22, 26-32
main\apps.py                          4      0   100%
main\migrations\0001_initial.py       6      0   100%
main\migrations\__init__.py           0      0   100%
main\models.py                       59      2    97%   6, 103
main\serializers.py                  20      0   100%
main\tasks.py                        15      7    53%   10-13, 21-23, 30-32
main\tests.py                        97      0   100%
main\urls.py                          3      0   100%
main\views.py                        80     18    78%   28, 36-44, 62-65, 89-92
manage.py                            11      2    82%   12-13
---------------------------------------------------------------
TOTAL                               364     43    88%
```

## Recommendations
- Aim for 90%+ total coverage; models and business logic should be especially well-tested.
- Add or update tests for major changes and to cover critical codepaths.
- Do **not** commit `.coverage` or `htmlcov/` files—those should be listed in `.gitignore`.
