# 02.00C · Debugging Python in VS Code

In the lecture, `shortage_check.py` has a bug: order 1058 prints **3 short** instead of **5 short**, because `available()` returned `record["on_hand"]` and ignored reserved units. We find it with breakpoints. `code/shortage_check.py` is the fixed version. To practise, change that line back to `return record["on_hand"]` and debug it.

```sh
# From the project root, with .venv active.
python "03- Build the Dashboard FastAPI Backend/02.00C-debugging/code/shortage_check.py"
```

In VS Code: open the file, add a breakpoint, choose **Python: debug current standalone file**, press **F5**, then step with **F10** / **F11**.

The lecture also debugs the FastAPI app from 02.01A with **Northstar: debug the API** (in the Run and Debug list).
