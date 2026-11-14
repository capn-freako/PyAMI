# Changelog

Notable changes to *PyIBIS-AMI* (`pyibis-ami` on PyPI).
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Releases before 10.0.0 are summarized from their
[GitHub release notes](https://github.com/capn-freako/PyAMI/releases), which have the full details.

For help porting code from v9.x, see
[Upgrading from v9.x](https://pyibis-ami.readthedocs.io/en/latest/install.html#upgrading-from-v9-x).

## [11.0.0] - Unreleased

For help porting code from v10.x, see
[Upgrading from v10.x](https://pyibis-ami.readthedocs.io/en/latest/install.html#upgrading-from-v10-x).

### Removed (breaking)

- *Traits*, *TraitsUI*, *Chaco*, *Enable* and *PyFace*. `AMIParamConfigurator`, `AmiParamTuner` (now a dataclass),
  `IBISModel`, `Component` and `Model` are plain Python classes. No compatibility shims.
- `make_param_traits()`, `trait_name_part()` (`display_name_part()` replaces it), the `pyibisami.ami.parser`
  re-export of `AMIParamConfigurator`, calling instances to open a GUI, `get_init()` opening a GUI,
  `IBISModel.observe()`, `model_dict`, `get_models()`, `comp_`, `pin_`, `pin_rlcs`, `Component.pin`,
  `Model.plot_iv`, and the Traits/UI views.
- Python 3.10 support (past end of life). Python 3.11-3.14 are supported.

### Changed (breaking)

- `IBISModel` selection is named after the IBIS keywords: `component_name`/`pin_name`/`model_name` (were
  `comp`/`pin`/`mod`), `component_choices`/`pin_choices`/`model_choices` (were `comps`/`pins`/`models`),
  `component` (was `comp_`), `pin` (a `Pin` record), and `select(component=, pin=, model=)`.
- Illegal values raise `pyibisami.events.InvalidValueError` (a `ValueError`) instead of `TraitError`.
- `IBISModel.alert`/`selection_changed` and `AMIParamConfigurator.values_changed`/`sim_corner_changed`
  are `pyibisami.events.Signal`s: `connect(callback)`.
- The `gui` extra is now `pyside6` and `matplotlib`. The GUI is rebuilt on Qt as embeddable widgets
  (`AmiParamEditor`, `IbisSelector`, `IbisBrowser`, `IbisAmiBrowser`, `ModelInfo`, `IVPlot`, `VTPlot`) and `open_gui()` dialogs.
- From 10.1.0: `IVReferences.vdd`/`given` hold `(typ, min, max)` tuples (were typical floats; use `supply()` and
  `reference()`), `IVData.rails` is a method, `IVData.vdd_min`/`vdd_max` are gone (use `supply(corner)`), and
  `typ_value()` is private.

### Added

- `[Rising Waveform]`/`[Falling Waveform]` tables are parsed (they were skipped): `Model.waveforms`, `rising`,
  `falling`, with their fixtures (`pyibisami.ibis.vt`). `[Composite Current]` is still skipped.
- `pyibisami-gui`: a viewer for `.ibs` files (selection, pin table, model info, I-V curves, V-T waveforms,
  the selected model's AMI parameters, warnings) and `.ami` files.
- The AMI parameter editor saves and loads presets (JSON), and resets to the defaults.
- `AMIParamConfigurator.iter_settable()`, `current_values()`, `apply_values()`, `reset_to_defaults()`;
  `AMIParameter.validate()`, `is_settable`, `choices`, `initial_value`.
- `IBISModel.from_text()`, `component_names`, `model_names`, `components`, `model_selectors`, `file_name` etc.;
  `Component.pin_table`; `Model.name`, `model_type` and its other keyword values, as read-only properties.
- `IVCurve.na_typ` (rows with an `NA` typical current; IBIS 8.0 p.91) and `IVCurve.at()`: plots leave those rows
  out of the typ trace (calculations use the interpolated value). An `NA` min/max is that row's typ, and is drawn.
- Per-corner I-V references: `IVReferences.vdd` and each `[... Reference]` are `(typ, min, max)`;
  `IVReferences.supply(corner)`/`reference(kw, corner)`, `IVData.reference(kw, corner)`, `ground_referenced(kw,
  corner)`, `impedance(kw, v_pin, corner)` and `rails(corner)`. Min/max curves are converted with their own
  reference (10.1.0 used the typ one for every corner).
- `IBISModel.choices_changed` (the choice lists changed, e.g. - by `model_types`, with the selection kept) and
  `IBISModel.last_alert` (the latest alert; the first model's fires while loading, before anyone can connect).
- `IVPlot(keyword=...)` shows one I-V table; `IbisBrowser` has a tab for each of Pulldown, Pullup, GND Clamp,
  POWER Clamp, Rising and Falling that the model has. Each I-V tab starts on its table's voltage range
  (`IVData.view_range()`: -Vcc to 2*Vcc for Pulldown/Pullup, -Vcc to Vcc for GND Clamp, Vcc to 2*Vcc for
  POWER Clamp), where clamp tables are cut; the rest is still plotted.

### Fixed

- An `Increment`/`Steps` parameter with max < min is skipped with a warning; it no longer stops the `.ami` file
  loading.
- I-V plots (`IVData.series()`, `IVCurve.ground_referenced()`): `[Pullup]`/`[POWER Clamp]` currents are no longer
  negated (IBIS currents are positive into the pin in every table), and each corner's Vcc-relative voltages are
  converted with that corner's reference (min/max curves were shifted by the typ-min/max difference).
- IBIS numbers with a trailing decimal point (e.g. - `1.`, `1.e3`) no longer stop the `.ibs` file loading.

## [10.1.0] - 14 Nov 2026 [Further I/V Table Parsing Improvements](https://github.com/capn-freako/PyAMI/releases/tag/v10.1.0)

### Added

- `[Pullup Reference]`, `[Pulldown Reference]`, `[POWER Clamp Reference]` and `[GND Clamp Reference]` are read
  (typical values; `IVReferences`). Without `[Voltage Range]`, Vdd comes from `[Pullup Reference]`, else
  `[POWER Clamp Reference]`. A `[Submodel]` inherits its model's references.
- I-V table spec warnings (e.g. - an `NA` typical current in the first or last row, an unusable table skipped)
  reach `Model.spec_warnings` and `IBISModel.ibis_parsing_errors`.
- `IVData.impedance(kw, v_pin)`, `reference(kw)`, `ground_referenced(kw)` and `rails`.

### Changed

- `zout`/`zin` are taken at a pin-voltage operating point: `Vmeas`; else (`zin`) (`Vinl` + `Vinh`) / 2; else
  midway between the two references (Vdd / 2 by default). Without `Vmeas`, `zout` was taken at half of each
  table's highest voltage. This changes PyBERT's IBIS Tx/Rx impedances for many models.
- `typ NA NA` in an I-V row means typ again: an `NA` min/max current is that row's typical current.
- Unusable required I-V tables give a parse-failure status (`LookupError` from `Model`) instead of a `ValueError`.

### Fixed

- `[Pullup]`/`[POWER Clamp]` tables (Vdd - Vpin) and referenced tables are read at the pin voltage; they were read
  at the table voltage, so e.g. - VDDQ-terminated ODT `zin` was wrong.
- I-V rows are read one line at a time: a short row no longer takes currents from the next one.
- Tables listed in decreasing voltage are sorted, so `impedance()` works on them. Repeated voltages (vertical
  steps, which IBIS allows) are kept, and never make a zero-width segment.
- `impedance(0.0)` measures at 0 V.

## [10.0.2] - 9 Nov 2026 [Fixed I/V Table "N/A" Parsing](https://github.com/capn-freako/PyAMI/releases/tag/v10.0.2)

### Fixed

- I-V tables may give `NA` for any current, including the typical one in all but the first and last rows
  (IBIS 8.0 Section 6.1, p.91). Such files used to fail to parse. A missing current is interpolated in voltage
  within its own column; a min/max one past the column's last values is the typical current.

## [10.0.1] - 8 Nov 2026 [Fixed broken [Submodel] support](https://github.com/capn-freako/PyAMI/releases/tag/v10.0.1)

### Added

- `[Submodel]` is parsed; `parse_ibis_file()` returns the submodels under `submodels`.
- `Dynamic_clamp` submodels that a receiver's `[Add Submodel]` adds in `Non-Driving` or `All` mode (e.g. - DRAM ODT)
  are in parallel with its input clamps in `Model.zin` (IBIS 8.0 Section 6.3).
- Split `C_comp` (`C_comp_pullup`, `C_comp_pulldown`, `C_comp_power_clamp`, `C_comp_gnd_clamp`; IBIS 5.0+):
  when there's no plain `C_comp`, `Model.c_comp` is their sum.

### Changed

- `Model.zin` is taken at `Vmeas` or, if there's none, at (`Vinl` + `Vinh`) / 2.

## [10.0.0] - 19 Oct 2026 [IBIS v8.0 Compliance](https://github.com/capn-freako/PyAMI/releases/tag/v10.0.0)

### Changed (breaking)

- The GUI, report and notebook dependencies are optional extras now: `gui` (chaco, enable, traitsui),
  `report` (matplotlib, reportlab, scipy), `notebook` (jupyter, papermill, ..., plus `report`) and `all`.
  The core (AMI/IBIS parsing, AMI DLL calls, `ami-config`, `check-ami`) needs none of them.
  The `gui` extra installs no Qt binding.
- SciPy is now in the `report` extra. `common.deconv_same()` uses NumPy only;
  `testing.test_defs.lossy_channel()`/`reflective_channel()` need SciPy.
- The PDF/plot reporting modules moved to the new `pyibisami.report` package
  (`testing.test_models`, `testing.ami_tests`, `testing.ami_tests_helpers`, `testing.ibis_file_tests`,
  `util.plot`, `util.reportlab`).
- `make_gui()`/`make_gui_items()` moved to `pyibisami.gui.ami_config`, and no longer return `Trait`s.
  `make_param_traits()` builds those.
- `AMIParamConfigurator`, `make_param_traits()` and `trait_name_part()` moved from `pyibisami.ami.parser`
  to the new `pyibisami.ami.configurator`. The old imports still work.
- Tap parameters (`-1`, `0`, `1`, ...) get trait names `pre1`, `post0`, `post1`, ...
  The names sent to the model, and the `fetch_param_val()`/`set_param_val()` paths, stay as written in the `.ami` file.
- *PyIBIS-AMI* only logs now, through loggers under `pyibisami`; it never prints or opens dialogs itself.
  `IBISModel.log()`, `IBISModel.log_txt` and the `debug` and `gui` arguments of `IBISModel` and
  `parse_ibis_file()` were removed. `IBISModel` sends its notices through its new `alert` event;
  `pyibisami.gui.ibis.show_alerts()` shows them as dialogs. CLIs take `-d/--debug`.
- `IBISModel` raises `ValueError` (`Couldn't parse IBIS file ...`, with the line and column) when the file
  doesn't parse, instead of logging a warning.
- `IBISModel.dll_file`/`ami_file` come from the selected model, not the file.
  The private `Model._exec32Wins`, etc., were removed; `Model.ami_files` and `Model.executables` remain.
- `Model.zout`/`slew`/`zin` are `None` (and the model has no such trait) where its `Model_type` or data
  gives no value.
- A Boolean `List` with no `Default` starts at its first value, not `False`.
- Viewer titles no longer mention *PyBERT*; the IBIS model selector's view `id` is now
  `pyibisami_ibis_model_selector`.

### Added

- `IBISModel(..., model_types=...)` offers only the pins and models of the given `Model_type`s
  (e.g. `TX_MODEL_TYPES`, `RX_MODEL_TYPES`); it can be changed later through the `model_types` trait.
- Direction-aware AMI executables for `I/O` models: `Model.get_ami_files(is_tx)`, `Model.ami_executables`
  (`AmiExecutable` tuples, with `Executable_Tx`/`Executable_Rx` direction) and `Model.is_io`.
- `IBISModel.ibis_dir`, `resolve_file()`, `dll_path` and `ami_path`, for the paths of the files an `.ibs` names.
- `IBISModel.comps`, the components offered for selection (those with a usable pin).
- `Model.iv_data` (`pyibisami.ibis.iv.IVData`/`IVCurve`): I-V tables without any GUI dependency.
  `Model.plot_iv` is built on first access and needs the `gui` extra.
- IBIS spec-rule warnings (`Model.spec_warnings`, the parsed file's `"warnings"`, and `ibis_parsing_errors`):
  `[Algorithmic Model]` use for each `Model_type`, `Executable` vs. `Executable_Tx`/`_Rx`, `.ami` extensions,
  missing `Vinl`/`Vinh`.
- Every `.ami` `Format` parses: `Increment` and `Steps` (offered as their legal values), `Corner` (follows the new
  `AMIParamConfigurator.sim_corner`), `Table`, `Gaussian`, `Dual-Dirac` and `DjRj` (sent as written).
  Usage `Dep` is accepted.
- `model.ami_params_string()` builds the `AMI_parameters_in` string.
- The AMI_Version 7.2 and 8.0 reserved parameter names
  (`Modulation_Levels`, `PAM_Offsets`, `PAM_Thresholds`, `Tx_Impulse_Input`, `Adaptation_Valid`,
  `Rx_Port_Order`, `Tx_Port_Order`).
- IBIS parsing of:
  true differential `*_diff` `Model_type`s; any OS in `Executable` lines; pin, signal and model names with
  punctuation (e.g. `TX+`, `DQ<0>`); `NA` for either of min/max; `NA` in a pin's R/L/C columns;
  `[Comment Char]`; `name=value` without spaces; `[Pin]` header words in any case.

### Fixed

- `.ami` parameter names and `Default` values are sent to the model as written (`Default` is read with the
  parameter's `Type`). Empty groups aren't sent. Descriptions lose their quotes.
- A parameter that can't be built is skipped, with a warning; the rest of the `.ami` file loads.
  Subparameters named like tags (e.g. `Corner`) are kept.
- A `List` parameter's dropdown no longer offers its default value twice.
- `set_param_val()` validates through the parameter's trait; tap tuners read their values from the traits.
- `IBISModel.get_pins_qualified()` used a removed `is_tx` attribute; it now goes by the pin's models'
  `Model_type`s (any model of a `[Model Selector]`).
- A component change to a pin of the same name updates the models offered; `pin_` is no longer stale.
- `zout`/`slew`/`zin` are found for every `Model_type` the data supports (e.g. `3-state`, `Open_*`).
- A `Vmeas` outside an I-V table no longer fails the file; the first table row no longer wraps around.
- Trailing `|` comments are dropped from text values; text after `[End]` is ignored, with a warning;
  `CIRCUITCALL` pins are dropped.
- `test-model` picks the executable by the interpreter's bitness and OS.
- `run-notebook` works on Python 3.10 and 3.11, and picks the `.ami` file for `--is_tx` on `I/O` models.
- The model viewers no longer crash on their `zout`/`slew`/`zin` and display values.

### Deprecated

- `ami-config` / `ami.config.ami_config()` now warn when used. Make your model configurator executable and
  have it call `ami.config.mk_model()` instead.

### Dependencies

- `click>=8.4.2,<9`, `traits>=7.1,<8` (were pinned); `reportlab==5.0.1`.

## [9.3.1] - 2026-08-17

### Added

- The source distribution includes a `requirements.txt` exported from `uv.lock`.

## [9.3.0] - 2026-08-15

### Added

- What *PyBERT* needs to tune IBIS-AMI model equalization: `AMIParamConfigurator.tunable_params` (#92).

### Fixed

- Hierarchical AMI parameter naming (#92).

## [9.2.0] - 2026-07-20

### Added

- Python 3.13 support (#91).

### Fixed

- The tap parser, and test sweep file naming (#89).

## [9.1.0] - 2026-06-18

### Added

- `check-ami` command: runs the IBIS 8.0 `[AMI Test Configuration]`s of an IBIS file and checks the results
  against their golden data (#85).

## [9.0.0] - 2026-05-25

### Changed (breaking)

- New model testing infrastructure, in plain Python, with PDF reports made with ReportLab: `test-model`.
  Parameter sweeps are `TestSweep` subclasses in Python modules (a `defaults_template.py` is generated).
- `ami.parser.parse_ami_file_contents()` returns separate lists of errors and warnings, and raises
  `RuntimeError` when the file doesn't parse.
- `ami.model.get_responses()` takes a maximum run length in place of `pad_bits` (it no longer overrides
  `Ignore_Bits`), returns a more specific type, and takes a `debug` flag.
- `IBISModel` no longer takes an `is_tx` argument.
- Stricter types for `ami.config.mk_model()`, `make_gui()` and `make_gui_items()`.

### Added

- Modules `testing`, `util.ami`, `util.misc`, `util.plot` and `util.reportlab`.
- `run-notebook` builds a default parameter sweep (#65).

### Fixed

- The `Clocks` array size, to prevent access violations (#78).

### Deprecated

- The `tools` modules; use `testing`.

## [8.1.0] - 2026-02-13

### Changed

- Better type specification of the recursive `AmiNode` type (#62).

## [8.0.0] - 2026-01-25

### Changed

- Development moved from pip and Tox to uv, still driven by `make` (#60).

### Fixed

- `(Format Corner ...)` AMI parameters (#58).

## [7.3.1] - 2025-12-24

### Changed (breaking)

- `AMIModel.ami_params_out` is a decoded `str`.

### Fixed

- The AMI parameter configuration dialog no longer grows wider than the screen (#56).
- Some IBIS and AMI parsing bugs.

## [7.2.7] - 2025-10-18

### Fixed

- Negative tap indices in AMI files.

## [7.2.5] - 2025-07-23

### Fixed

- Miscellaneous fixes made for *PyBERT* v9.1.2.

## [7.2.4] - 2025-07-12

### Fixed

- A crash when a String parameter's `Format` was left as `None`.

## [7.2.3] - 2025-05-01

### Fixed

- Passing String parameters to the model.

### Changed

- Assertions removed from the code base, except in notebooks (#52).

## [7.2.2] - 2025-04-06

### Fixed

- AMI model initialization no longer crashes when no `Info` parameters are given.

### Changed

- Build infrastructure improvements.

## [7.2.0] - 2025-03-18

### Changed (breaking)

- Python 3.9 support dropped; Python 3.10-3.12 supported.
- Wheel and sdist file names are lower case.

### Added

- Type annotations throughout.
- `Tap` parameter type.
- AMI reserved parameter names as a `dataclass`.
- Cleaner AMI parameter configurator GUIs, and more documentation.

### Fixed

- A crash on models with only one of `[POWER Clamp]` and `[GND Clamp]`.
- Like-named AMI parameters below the top level were conflated.

### Deprecated

- Non-executable model configurators; use executable ones.

## [6.2.2] - 2025-02-23

### Fixed

- `run-notebook` with models generated by *ibisami*.

## [6.2.1] - 2025-02-22

### Added

- `run-notebook` command: runs the IBIS-AMI model testing notebook on a model (#48).

## [6.2.0] - 2024-09-09

### Changed (breaking)

- `ami.model.get_responses()` returns only the impulse responses.

### Added

- Output parameters are captured from each `GetWave()` call.

### Fixed

- One extra clock-times slot, to prevent segmentation faults.
- CTLE step response shifted one UI right; `GetWave()` input gets a prequel, to remove step response noise.
- Fixes for macOS on Apple silicon; `IBIS_AMI_Checker` notebook finishing touches.

## [5.1.4] - 2024-04-23

### Fixed

- `FLOAT`/`TAP` parameters use C type `double`, not `float`.

## [5.1.3] - 2024-04-11

### Changed

- Model configurators (e.g. `rx.py`) are executable and drive model configuration, using the library.

## [5.1.2] - 2024-04-09

### Changed

- Updated to the current Enable/Chaco/Traits/UI; pip-installable.

## [5.1.1] - 2024-02-12

### Fixed

- Rx input termination in generated IBIS models.

## [4.1.1] - 2023-04-20

### Changed

- Single-source versioning.

## [4.0.0] - 2022-11-16

### Changed

- pip-installable, with a `src/` layout and `pyproject.toml`.

## [3.5.5] - 2022-02-19

### Fixed

- AMI parameter parsing fragilities.

## [3.4.1] - 2021-08-16

### Changed

- Clean-ups for the *DesignCon 2021 Bootcamp* exercises.

## [3.3.2] - 2020-01-21

### Fixed

- IBIS files without `[Date]`, and models with incomplete `[Algorithmic Model]` sections, failed to parse.

## [3.3] - 2019-12-02

### Changed

- Python 3 support.

## [2.0.1] - 2017-01-02

### Fixed

- Fixes made while testing *PyBERT* v2.0.1 against several IBIS-AMI models.

## [1.1.2] - 2015-05-13

### Fixed

- A crash when loading models without `GetWave()`.

## [1.1] - 2015-04-17

### Fixed

- `AMIModelInitializer.__init__()` handling of extra keyword arguments.

[10.0.0]: https://github.com/capn-freako/PyAMI/compare/v9.3.1...HEAD
[9.3.1]: https://github.com/capn-freako/PyAMI/compare/v9.3.0...v9.3.1
[9.3.0]: https://github.com/capn-freako/PyAMI/releases/tag/v9.3.0
[9.2.0]: https://github.com/capn-freako/PyAMI/releases/tag/v9.2.0
[9.1.0]: https://github.com/capn-freako/PyAMI/releases/tag/v9.1.0
[9.0.0]: https://github.com/capn-freako/PyAMI/releases/tag/v9.0.0
[8.1.0]: https://github.com/capn-freako/PyAMI/releases/tag/v8.1.0
[8.0.0]: https://github.com/capn-freako/PyAMI/releases/tag/v8.0.0
[7.3.1]: https://github.com/capn-freako/PyAMI/releases/tag/v7.3.1
[7.2.7]: https://github.com/capn-freako/PyAMI/releases/tag/v7.2.7
[7.2.5]: https://github.com/capn-freako/PyAMI/releases/tag/v7.2.5
[7.2.4]: https://github.com/capn-freako/PyAMI/releases/tag/v7.2.4
[7.2.3]: https://github.com/capn-freako/PyAMI/releases/tag/v7.2.3
[7.2.2]: https://github.com/capn-freako/PyAMI/releases/tag/v7.2.2
[7.2.0]: https://github.com/capn-freako/PyAMI/releases/tag/v7.2.0
[6.2.2]: https://github.com/capn-freako/PyAMI/releases/tag/v6.2.2
[6.2.1]: https://github.com/capn-freako/PyAMI/releases/tag/v6.2.1
[6.2.0]: https://github.com/capn-freako/PyAMI/releases/tag/v6.2.0
[5.1.4]: https://github.com/capn-freako/PyAMI/releases/tag/v5.1.4
[5.1.3]: https://github.com/capn-freako/PyAMI/releases/tag/v5.1.3
[5.1.2]: https://github.com/capn-freako/PyAMI/releases/tag/v5.1.2
[5.1.1]: https://github.com/capn-freako/PyAMI/releases/tag/5.1.1
[4.1.1]: https://github.com/capn-freako/PyAMI/releases/tag/4.1.1
[4.0.0]: https://github.com/capn-freako/PyAMI/releases/tag/4.0.0
[3.5.5]: https://github.com/capn-freako/PyAMI/releases/tag/3.5.5
[3.4.1]: https://github.com/capn-freako/PyAMI/releases/tag/v3.4.1
[3.3.2]: https://github.com/capn-freako/PyAMI/releases/tag/v3.3.2
[3.3]: https://github.com/capn-freako/PyAMI/releases/tag/v3.3
[2.0.1]: https://github.com/capn-freako/PyAMI/releases/tag/v2.0.1
[1.1.2]: https://github.com/capn-freako/PyAMI/releases/tag/v1.1.2
[1.1]: https://github.com/capn-freako/PyAMI/releases/tag/v1.1
