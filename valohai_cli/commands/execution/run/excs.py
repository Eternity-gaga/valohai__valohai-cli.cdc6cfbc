from typing import Iterable

import click

from valohai_cli.exceptions import APIError
from valohai_cli.utils.api_error_utils import find_error


class ExecutionCreationAPIError(APIError):

    def get_hints(self) ->Iterable[str]:
        """TODO: Implement this function"""
        hints = []
        
        # Check for common error patterns and add relevant hints
        if find_error(self.response, 'project', 'does not exist'):
            hints.append("The specified project may not exist. Check your project name or ID.")
        
        if find_error(self.response, 'step', 'required'):
            hints.append("A step name is required for execution creation.")
            
        if find_error(self.response, 'environment', 'invalid'):
            hints.append("The specified environment may not be available. Check your environment settings.")
            
        if find_error(self.response, 'resources', 'insufficient'):
            hints.append("You may not have sufficient resources. Try requesting fewer resources or check your quota.")
            
        if find_error(self.response, 'permission', 'denied'):
            hints.append("You may not have permission to create executions in this project. Check your access rights.")
            
        if not hints:  # If no specific hints were found
            hints.append("Check your execution parameters and try again.")
            hints.append("Verify that all required dependencies are properly configured.")
            
        return hints
