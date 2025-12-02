from setuptools import setup, find_packages

setup(
    name='modbus-tcp-simulator',
    version='0.1.0',
    author='Your Name',
    author_email='your.email@example.com',
    description='A Modbus TCP server simulator for testing purposes.',
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    install_requires=[
        'PyQt5',
        'pymodbus',  # Assuming pymodbus is the library used for Modbus functionality
    ],
    entry_points={
        'console_scripts': [
            'modbus-tcp-simulator=main:main',  # Adjust according to your main function location
        ],
    },
)