# colcon-meson

A colcon extension for building [Meson](https://mesonbuild.com) packages.

Install from the Python Package Index via:
```sh
pip install colcon-meson
```

## Passing Meson arguments

Arguments can be passed to `meson setup` via `--meson-args`:
1. set build options defined in `meson_options.txt`:
    ```sh
    colcon build --packages-select $PACKAGE --meson-args \
        -D$ARG1=$PARAM1 \
        -D$ARG2=$PARAM2
    ```
2. set the build type:
    ```sh
    colcon build --packages-select $PACKAGE --meson-args \
        --buildtype=debugoptimized
    ```

See `meson setup -h` for a detailed list of arguments.

## ROS packages

A Meson project with a `package.xml` that declares the build type `meson` is built as a ROS package:
```xml
<export>
  <build_type>meson</build_type>
</export>
```

Its install prefix is added to `AMENT_PREFIX_PATH`, and the package marker in the ament resource index and the `package.xml` are installed if the project does not install them itself. `ros2 pkg`, `ros2 run` and `ros2 launch` then find the package like one built with `ament_cmake` or `ament_python`.
