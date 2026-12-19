# Copyright 2026 Spencer Diehl
# Licensed under the Apache License, Version 2.0

"""Test tasks that run 'meson test' for 'meson' and 'ros.meson' packages."""

from argparse import ArgumentParser
import os
from pathlib import Path
import shutil

# colcon
from colcon_core.event.test import TestFailure
from colcon_core.logging import colcon_logger
from colcon_core.shell import get_command_environment
from colcon_core.task import run
from colcon_core.task import TaskExtensionPoint

logger = colcon_logger.getChild(__name__)

# 'meson test' writes its results in the JUnit format to this file
JUNIT_RESULT = Path("meson-logs") / "testlog.junit.xml"


class MesonTestTask(TaskExtensionPoint):
    """Task to test a Meson project."""

    def __init__(self):
        """Initialise the test task by discovering meson."""
        super().__init__()

        self.meson_path = shutil.which("meson")

    def add_arguments(self, *, parser: ArgumentParser):
        """Add new arguments to the colcon test argument parser.

        Args:
            parser (ArgumentParser): argument parser
        """
        parser.add_argument('--meson-test-args',
                            nargs='*', metavar='*',
                            type=str.lstrip, default=[],
                            help="Pass 'test' arguments to Meson projects.",
                            )

    async def test(self, *, additional_hooks=None):
        """Run the tests of a Meson project with 'meson test'.

        Returns:
            int: return code
        """
        args = self.context.args

        assert os.path.exists(args.build_base), 'Has this package been built before?'

        try:
            env = await get_command_environment('test', args.build_base, self.context.dependencies)
        except RuntimeError as e:
            logger.error(str(e))
            return 1

        junit_result = Path(args.build_base) / JUNIT_RESULT
        if junit_result.exists():
            junit_result.unlink()

        cmd = []
        cmd += [self.meson_path]
        cmd += ["test"]
        # the project has been built by 'colcon build'
        cmd += ["--no-rebuild"]
        cmd += ["--print-errorlogs"]
        if args.meson_test_args:
            cmd += args.meson_test_args

        completed = await run(self.context, cmd, cwd=args.build_base, env=env)

        # copy the test results to a custom location
        if args.test_result_base and args.test_result_base != args.build_base and junit_result.exists():
            dst = Path(args.test_result_base) / JUNIT_RESULT
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(junit_result, dst)

        # 'meson test' returns the number of failed tests
        if completed.returncode:
            if not junit_result.exists():
                # the tests did not run
                return completed.returncode
            self.context.put_event_into_queue(TestFailure(self.context.pkg.name))
        # the return code should still be 0 when tests fail


class RosMesonTestTask(TaskExtensionPoint):
    """Task to test a Meson project with a package.xml."""

    async def test(self):
        """Run the tests of a Meson project with a package.xml.

        Returns:
            int: return code
        """
        meson_extension = MesonTestTask()
        meson_extension.set_context(context=self.context)
        return await meson_extension.test()
