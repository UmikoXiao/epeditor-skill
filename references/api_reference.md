# Epeditor API Reference

This document provides a comprehensive reference for the `epeditor` library, enabling the Agent to write scripts for batch parameter tuning, simulation, and result reading of EnergyPlus IDF files.

## 1. Core Classes

### `IDFModel`
The main class representing an EnergyPlus baseline model. It extends `eppy.modeleditor.IDF`.

**Initialization:**
```python
import epeditor as ed
# Initialize with a baseline IDF file
model = ed.IDFModel(r'path/to/baseline.idf')

# Initialize with an existing results folder (for reading results without simulating)
model = ed.IDFModel(r'path/to/baseline.idf', folder=r'path/to/results')
```

**Key Methods:**
- `model.eval(idfclass, name, field)`: Strictly matches and returns an `IDFSearchResult`.
- `model.search(keyword, searchtype=ed.ANYTHING, strict=False)`: Flexible search. `searchtype` can be `ed.CLASS`, `ed.OBJECT`, `ed.FIELD`, or `ed.ANYTHING`.
- `model.write(group_editor, folder)`: Generates batch IDF files based on the `group_editor` and saves them to `folder`.
- `model.simulation(epw, overwrite=True, process_count=4)`: Runs parallel simulations using the specified EPW weather file.
- `model.group_result(variable, calculator, frequency=ed.Monthly, cases=None)`: Reads and aggregates results across multiple cases.
- `model.case_result(variable, case, frequency=ed.Monthly)`: Reads results for a specific case.

### `IDFEditor`
Defines parameter modifications for a specific field of an IDF object.

**Initialization:**
```python
# Using a search result
result = model.eval('Zone', 'Block1:Zone1', 'Floor_Area')
editor = ed.IDFEditor(result, _sampler=ed.generator.arange, args=[100, 200, 10])

# Using string evaluation directly
editor = ed.IDFEditor.eval(model, 'Material>Concrete Block>Conductivity')
editor.apply_generator(ed.generator.uniform, [0.4, 0.6, 8])
```

### `IDFGroupEditor`
Groups multiple `IDFEditor` instances to apply them simultaneously.

**Initialization & Usage:**
```python
# Group editors (parameters are matched positionally)
geditor = ed.IDFGroupEditor.group([editor1, editor2], [editor3])

# Cross product of groups (e.g., 8 params * 6 params = 48 cases)
geditor.cross(ed.IDFGroupEditor(editor4))

# Save and load parameter records
geditor.to_csv('parameters_record.csv')
geditor = ed.IDFGroupEditor.load(model, 'parameters_record.csv')
```

## 2. Generators (Sampling Methods)

Available in `ed.generator`:
- `original`: Keeps the original value. `args=[value]`
- `linspace`: Linear spacing. `args=[start, end, num]`
- `arange`: Step-based spacing. `args=[start, end, step]`
- `uniform`: Uniform random sampling. `args=[low, high, size]`
- `gaussian`: Normal distribution. `args=[median, scale, size]`
- `bernoulli`: Binomial distribution. `args=[times, probability, size]`
- `power`: Power distribution. `args=[max, a, size]`
- `random`: Random sampling. `args=[min, max, size]`
- `enumerate`: Direct list of values. `args=[[val1, val2, ...]]` (Note the nested list)

## 3. Result Reading

### `Variable`
Defines the target output to extract.
```python
# Format: Variable(key, type, unit)
var_elec = ed.Variable(None, "Electricity:Facility", "J")
var_temp = ed.Variable("Block1:Zone1", "Zone Mean Air Temperature", "C")
```

### `IDFResult`
Returned by `group_result` and `case_result`.
- `result.data`: Access the underlying numpy array.
- `result.to_csv(path)`: Export results to a CSV file.
- `result.save(path)`: Export results to a NPY binary file.

## 4. Common Workflows

### Workflow 1: Generate Parameter Table Only
```python
import epeditor as ed
model = ed.IDFModel('baseline.idf')
editor1 = ed.IDFEditor.eval(model, 'Material>Wall>Thickness')
editor1.apply_generator(ed.generator.linspace, [0.1, 0.3, 5])
geditor = ed.IDFGroupEditor.group([editor1])
geditor.to_csv('params.csv')
```

### Workflow 2: Batch Edit and Simulate
```python
import epeditor as ed
model = ed.IDFModel('baseline.idf')
geditor = ed.IDFGroupEditor.load(model, 'params.csv')
model.write(geditor, 'output_folder')
model.simulation(epw='weather.epw', process_count=4)
```

### Workflow 3: Read Results
```python
import epeditor as ed
import numpy as np
model = ed.IDFModel('baseline.idf', folder='output_folder')
var = ed.Variable(None, "Electricity:Facility", "J")
# Get mean monthly electricity across all cases
result = model.group_result(var, calculator=np.mean, frequency=ed.Monthly)
result.to_csv('results.csv')
```
