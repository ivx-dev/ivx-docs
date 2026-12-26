# The layout's algebra, as a model that runs

The reference for IVX-HMI Architecture section 20.11e. It is no product code: it is the specification in a form
that can be asked.

- `layout_model.py`: the facts, the decision `phi(state)`, and the events (`step`, `run`).
- `check_model.py`: the rows of 20.11c and 20.11d as cases, and a walk over every state a cast of applications
  can reach, with the laws of 20.11e checked at each state and step.

```
python3 check_model.py nav,radio,climate      # the rows, then one cast walked whole
python3 check_model.py                        # every cast of the list; the casts of three `left` views take long
```

A test of the product asks the model for the expected screen:

```python
from layout_model import run, phi
phi(run([("open", "radio"), ("open", "nav")]))
# {'holder': 'nav', 'top': 'radio', 'left': 1, 'nina': 1, 'rect': (455, 455, 370)}
```

Where the model says something other than the tables of 20.11c and 20.11d (20.11e, part 8), the tables stand
until the product owner has said.
