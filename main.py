import asyncio
from dotenv import load_dotenv
from src.core.controller import SimulationController

# Load environment variables
load_dotenv()

async def main():
    controller = SimulationController()
    await controller.run()

if __name__ == "__main__":
    asyncio.run(main())