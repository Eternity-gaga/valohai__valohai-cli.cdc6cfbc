import click

from valohai_cli.exceptions import CLIException
from valohai_cli.utils.cli_utils import counter_argument
from valohai_cli.utils.ssh import (
    get_ssh_details_with_retry,
    make_ssh_connection,
    select_private_key_from_possible_directories,
)


@click.command()
@counter_argument
@click.option(
    "--private-key-file",
    default=None,
    type=click.Path(file_okay=True, exists=True),
    help="Private SSH key to use for the connection.",
)
@click.option(
    "--address",
    default=None,
    help='Address of the container in "ip:port" format. If not provided, '
    "the address from the execution will be used.",
)
def ssh(counter: int, private_key_file: str, address: str) ->None:
    """
    Make SSH Connection to the execution container.
    """
    ssh_details = get_ssh_details_with_retry(counter)
    if not private_key_file:
        private_key_file = select_private_key_from_possible_directories()
    if not private_key_file:
        raise CLIException('No private key file specified and none could be found automatically')
    
    if address:
        # If address is provided, override the one from ssh_details
        ssh_details['address'] = address
    
    make_ssh_connection(
        ssh_details=ssh_details,
        private_key_file=private_key_file,
    )
